---
name: concurrency-and-data
description: Covers Android concurrency and data persistence with Kotlin coroutines and Flow (structured concurrency, main-safety, StateFlow/SharedFlow, stateIn/shareIn, lifecycle-aware collection, cancellation and exceptions), Room (DAO with Flow, transactions, migrations), DataStore, Retrofit or Ktor with kotlinx.serialization, timeouts, WorkManager, and offline-first sync. Use when writing coroutines, Flow, StateFlow, Room, DataStore, Retrofit, Ktor, WorkManager, background sync, or fixing ANRs, leaks, cancellation bugs, or database migrations on Android.
---

# Concurrency and Data on Android

## Contents
- Overview
- When to Use (and NOT)
- Coroutines and Structured Concurrency
- Main-Safety
- Flow Essentials
- Lifecycle-Aware Collection
- Cancellation and Exceptions
- Room
- DataStore
- Networking: Retrofit or Ktor
- WorkManager
- Offline-First Sync Sketch
- Checklist
- Pitfalls

## Overview

Every coroutine belongs to a scope tied to a lifecycle; every `suspend` function is safe to call from the main thread; reads are `Flow`s from a local source of truth; work that must finish after the user leaves goes to WorkManager. Most Android concurrency bugs are a violation of one of those four rules.

## When to Use (and NOT)

Use when adding background work, exposing data as Flow, persisting data, calling an API, or debugging leaks, ANRs, or "job was cancelled" errors.

Do NOT reach for `SharedFlow` event buses, custom thread pools, RxJava, or a sync engine before the simple version (a DAO `Flow`, a `suspend` call, one worker) is proven insufficient.

## Coroutines and Structured Concurrency

| Scope | Cancelled when | Use for |
| :--- | :--- | :--- |
| `viewModelScope` | ViewModel cleared | Screen work: loading, refresh, saving |
| `lifecycleScope` / `viewLifecycleOwner.lifecycleScope` | Lifecycle destroyed | View-system UI work |
| `rememberCoroutineScope()` | Composable leaves composition | UI animations, snackbars from click handlers |
| Injected `@ApplicationScope` (`SupervisorJob()`) | Never (process) | Work that must outlive a screen but not the process |
| WorkManager | Survives process death | Uploads, sync, guaranteed work |

Never `GlobalScope`: it is unstructured, untestable, and leaks. `viewModelScope` already uses `SupervisorJob() + Dispatchers.Main.immediate`.

## Main-Safety

A `suspend` function must be callable from `Dispatchers.Main` without blocking. The function that does the blocking work moves itself off the main thread:

```kotlin
class AttachmentRepository @Inject constructor(
    @ApplicationContext private val context: Context,
    @IoDispatcher private val io: CoroutineDispatcher,
) {
    suspend fun readBytes(uri: Uri): ByteArray = withContext(io) {
        checkNotNull(context.contentResolver.openInputStream(uri)) { "Cannot open $uri" }.use { it.readBytes() }
    }
}
```

- Room `suspend`/`Flow` DAO methods, Retrofit `suspend` functions, and DataStore are already main-safe; do not wrap them again.
- Use `Dispatchers.Default` for CPU work (sorting, diffing, parsing large payloads), `Dispatchers.IO` for blocking I/O.
- Inject dispatchers (see `../dependency-injection/SKILL.md`) so tests can substitute a `TestDispatcher`.

## Flow Essentials

- **Cold** `flow { }`: runs per collector, starts on collect (DAO queries, API polling).
- **Hot** `StateFlow`: always has a value, conflates, replays the latest to new collectors. Use for state.
- **Hot** `SharedFlow`: configurable replay/buffer, no initial value. Use for broadcasts; avoid for one-shot UI events (prefer state).
- `stateIn(scope, SharingStarted.WhileSubscribed(5_000), initial)` turns a cold flow into UI state; `shareIn` shares one upstream among several collectors without a current value.

```kotlin
val results: StateFlow<List<Task>> = query
    .debounce(300)                       // may require @OptIn(FlowPreview::class)
    .distinctUntilChanged()
    .flatMapLatest { q -> repository.search(q) }   // @OptIn(ExperimentalCoroutinesApi::class)
    .map { list -> list.sortedBy { it.dueAt } }
    .flowOn(defaultDispatcher)           // affects upstream operators only
    .catch { e -> emit(emptyList()); log(e) }   // catches upstream errors only
    .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())
```

`catch` completes the flow after handling; to keep a long-lived stream alive, catch inside `flatMapLatest` or use `retryWhen`.

## Lifecycle-Aware Collection

```kotlin
// Compose
val state by viewModel.uiState.collectAsStateWithLifecycle()

// Views / Fragments
viewLifecycleOwner.lifecycleScope.launch {
    viewLifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
        viewModel.uiState.collect { render(it) }
    }
}
```

`collectAsState()` and `lifecycleScope.launch { flow.collect {} }` keep collecting in the background, wasting battery and keeping upstream (GPS, sockets) alive.

## Cancellation and Exceptions

- Cancellation is cooperative. Long loops check `ensureActive()` or call suspending functions.
- Never swallow `CancellationException`. `catch (e: Exception)` and `runCatching` catch it; rethrow it first.
- `withTimeout` throws `TimeoutCancellationException` (a `CancellationException`); prefer `withTimeoutOrNull` and handle `null`.
- `launch` propagates exceptions to the parent; `async` holds them until `await()`. Under a regular `Job`, one failing child cancels its siblings; use `supervisorScope { }` or a `SupervisorJob` when children are independent.
- `CoroutineExceptionHandler` is a last-resort logger for root coroutines, not error handling.

```kotlin
suspend fun loadDashboard() = supervisorScope {
    val profile = async { profileRepo.load() }
    val stats = async { statsRepo.load() }
    // stats failing does not cancel profile; catching IOException leaves cancellation untouched
    Dashboard(profile = profile.await(), stats = try { stats.await() } catch (e: IOException) { null })
}
```

## Room

```kotlin
@Entity(tableName = "tasks")
data class TaskEntity(
    @PrimaryKey val id: String,
    val title: String,
    val dueAtEpochMs: Long,
    val done: Boolean,
    val syncState: SyncState = SyncState.SYNCED,   // enum; Room stores its name
    val updatedAtEpochMs: Long,
)

@Dao
interface TaskDao {
    @Query("SELECT * FROM tasks ORDER BY dueAtEpochMs") fun observeAll(): Flow<List<TaskEntity>>
    @Query("SELECT * FROM tasks WHERE syncState != 'SYNCED'") suspend fun pending(): List<TaskEntity>
    @Upsert suspend fun upsertAll(tasks: List<TaskEntity>)
    @Query("DELETE FROM tasks WHERE id IN (:ids)") suspend fun deleteAll(ids: List<String>)

    @Transaction
    suspend fun replace(remove: List<String>, add: List<TaskEntity>) { deleteAll(remove); upsertAll(add) }
}

@Database(entities = [TaskEntity::class], version = 2, exportSchema = true,
    autoMigrations = [AutoMigration(from = 1, to = 2)])
abstract class AppDatabase : RoomDatabase() { abstract fun taskDao(): TaskDao }
```

- `Flow` queries re-emit whenever a table they read changes; one-shot reads are `suspend`; multi-statement writes use a `@Transaction` DAO method or `db.withTransaction { }`.
- Keep `exportSchema = true`, set the schema directory (Room Gradle plugin, `libs.plugins.room`), and commit the JSON schemas. Use `AutoMigration` for additive changes and a manual `Migration` for renames/splits; test migrations with `MigrationTestHelper`.
- `fallbackToDestructiveMigration()` deletes user data. Only for caches you can re-download.
- Room's multiplatform releases changed some migration and driver APIs; check current docs for your version.

## DataStore

**Preferences DataStore** (key-value, no schema) for a few flags and settings; **typed DataStore** (Proto, or a kotlinx.serialization `Serializer`) for structured settings that need type safety.

```kotlin
private val Context.settings by preferencesDataStore(name = "settings")
private val DARK_THEME = booleanPreferencesKey("dark_theme")

class SettingsRepository @Inject constructor(@ApplicationContext context: Context) {
    private val store = context.settings
    val darkTheme: Flow<Boolean> = store.data.map { it[DARK_THEME] ?: false }
    suspend fun setDarkTheme(on: Boolean) { store.edit { it[DARK_THEME] = on } }
}
```

One DataStore instance per file per process (the delegate ensures it). Never read `SharedPreferences` synchronously on the main thread; migrate with `SharedPreferencesMigration`. DataStore is not a database: lists of records go in Room.

## Networking: Retrofit or Ktor

```kotlin
val json = Json { ignoreUnknownKeys = true; explicitNulls = false }

val okHttp = OkHttpClient.Builder()
    .connectTimeout(10, TimeUnit.SECONDS)
    .callTimeout(30, TimeUnit.SECONDS)
    .build()

// Retrofit.Builder().client(okHttp).addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
```

Ktor (`HttpClient(OkHttp) { install(ContentNegotiation) { json(json) }; install(HttpTimeout) { ... } }`) fits Kotlin Multiplatform projects. Pick one per app. Either way:

- `@Serializable` DTOs live in the network layer and are mapped before leaving the repository.
- Retrofit `suspend` functions throw `HttpException` on non-2xx and `IOException` on connectivity failures; translate both into domain errors at the repository.
- Set timeouts explicitly; retries with backoff belong in WorkManager or an explicit retry loop, not an unbounded OkHttp interceptor.

## WorkManager

For deferrable work that must run even if the app is closed or the device restarts: uploads, sync, cleanup. Not for work the user waits on (use `viewModelScope`) or exact-time alarms.

```kotlin
@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted params: WorkerParameters,
    private val syncer: TaskSyncer,
) : CoroutineWorker(context, params) {
    override suspend fun doWork(): Result =
        if (syncer.sync()) Result.success() else if (runAttemptCount < 5) Result.retry() else Result.failure()
}

fun WorkManager.requestSync() = enqueueUniqueWork(
    "task-sync", ExistingWorkPolicy.KEEP,
    OneTimeWorkRequestBuilder<SyncWorker>()
        .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
        .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
        .build(),
)
```

Unique work names prevent duplicate jobs; periodic work has a 15-minute minimum interval. Hilt workers need `HiltWorkerFactory` configured via `Configuration.Provider`; check current docs for the setup.

## Offline-First Sync Sketch

1. **Write locally first.** The repository writes the change to Room with `syncState = PENDING` and `updatedAt = now`, then calls `workManager.requestSync()`. The UI updates instantly from the DAO `Flow`.
2. **Push.** The worker reads `dao.pending()`, sends them to the server, and marks them `SYNCED` (or keeps them pending on failure).
3. **Pull.** Fetch changes since the last sync token/timestamp (stored in DataStore) and apply them in one transaction.
4. **Conflicts.** Choose a rule explicitly (server wins, last-write-wins by `updatedAt`, or field-level merge) and write it down. Undefined conflict handling is the main source of lost data.
5. **Deletes.** Use tombstones (`deleted = true`, synced, then purged), or deleted rows reappear on the next pull.

## Checklist

- [ ] No `GlobalScope`; every coroutine has a lifecycle-bound scope or WorkManager
- [ ] All `suspend` functions main-safe; dispatchers injected
- [ ] UI collects with `collectAsStateWithLifecycle()` / `repeatOnLifecycle`
- [ ] `CancellationException` rethrown everywhere exceptions are caught
- [ ] DAO reads return `Flow`; multi-step writes are transactional
- [ ] `exportSchema = true`, schemas committed, migrations tested
- [ ] Guaranteed work uses unique WorkManager requests with constraints and backoff

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| `catch (e: Exception)` around suspend calls breaks cancellation | Catch `CancellationException` first and rethrow |
| `withContext(Dispatchers.IO)` around Room/Retrofit calls everywhere | Remove; they are already main-safe |
| `collectAsState()` keeps GPS/socket alive in background | `collectAsStateWithLifecycle()` |
| Destructive migration in production | Auto or manual migrations plus migration tests |
| Sync launched from `viewModelScope`, lost when user leaves | Enqueue unique WorkManager work |
