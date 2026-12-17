---
name: app-architecture
description: Applies Google's recommended Android app architecture with Kotlin and Compose, covering UI/domain/data layers, ViewModel exposing one StateFlow<UiState>, unidirectional data flow, repositories as single source of truth, offline-first with Room, DTO/entity/domain mapping, error modeling, process death and SavedStateHandle, navigation boundaries, and modularization. Use when designing or reviewing Android architecture, structuring a ViewModel or repository, deciding whether to add a domain layer or use cases, planning packages or modules, or building a feature end to end.
---

# Android App Architecture

## Contents
- Overview
- When to Use (and NOT)
- Layers at a Glance
- UI Layer: One UiState, Unidirectional Flow
- Domain Layer: Optional
- Data Layer: Repositories and Offline-First
- Mapping at Boundaries
- Error Modeling
- Process Death and SavedStateHandle
- Navigation Boundaries
- Package Structure and Modularization
- Feature Sketch End to End
- Checklist
- Pitfalls

## Overview

Google's guidance (developer.android.com/topic/architecture) boils down to: UI observes immutable state, events flow up, data flows down, and a repository owns each type of data. Everything else (use cases, modules, mappers) is optional and should be added only when it removes real duplication or coupling. A 3-screen app is UI + data layers in one module.

## When to Use (and NOT)

Use when starting an app or feature, reviewing a ViewModel/repository, or untangling a screen where business logic lives in composables.

Do NOT use this as a license to add layers: no domain layer, mapper class, or Gradle module "for later". Each one must pay for itself today (see `engineering-principles`).

## Layers at a Glance

| Layer | Contains | Depends on | Required? |
| :--- | :--- | :--- | :--- |
| UI | Composables, ViewModels, UiState | Domain or data | Yes |
| Domain | Use cases (`GetX`, `SyncY`), pure Kotlin | Data (interfaces) | No |
| Data | Repositories, data sources (Room, network, DataStore), models | Nothing above it | Yes |

Dependencies point inward/downward. The data layer never imports ViewModels or Compose.

## UI Layer: One UiState, Unidirectional Flow

1. Model screen state as one immutable type. Use a data class when fields combine freely; a sealed interface when states are mutually exclusive.
2. Expose exactly one `StateFlow<UiState>` built with `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), initial)`. The 5 s window keeps upstream alive across configuration changes but stops it when the app is backgrounded.
3. UI calls plain functions on the ViewModel (`onRefresh()`, `onQueryChange(q)`). Those update state or call the data layer; new state flows back down.
4. Collect with `collectAsStateWithLifecycle()` in a thin "route" composable; pass plain values and lambdas to a stateless screen composable that previews and tests easily.
5. One-off effects (snackbar, navigate after save): prefer modeling them as state (`userMessage: String?` plus `onMessageShown()`) over a `Channel`/`SharedFlow`, which can drop events when no collector is active.

```kotlin
sealed interface TaskDetailUiState {
    data object Loading : TaskDetailUiState
    data class Success(val task: Task, val isSaving: Boolean = false) : TaskDetailUiState
    data class Error(val message: String) : TaskDetailUiState
}
```

ViewModels must not hold `Context`, `View`, or `NavController` references. Keep composable-only state (scroll position, text field focus, expanded menus) in the composable with `remember`/`rememberSaveable`.

## Domain Layer: Optional

Add a use case only when logic is (a) reused by several ViewModels, or (b) complex enough to deserve isolated tests (combining repositories, business rules). A use case that forwards one repository call is noise; delete it.

```kotlin
class GetOverdueTasksUseCase @Inject constructor(
    private val tasks: TaskRepository,
    private val clock: Clock,
) {
    operator fun invoke(): Flow<List<Task>> =
        tasks.observeTasks().map { list -> list.filter { it.dueAt < clock.instant() && !it.done } }
}
```

## Data Layer: Repositories and Offline-First

- A repository is the single source of truth for one data type and the only public entry to it. Data sources (DAO, API service, DataStore) are implementation details.
- Offline-first: the UI reads from Room only. Network results are written to Room, and the `Flow` from the DAO emits the update. The UI never merges network and cache itself.
- Reads return `Flow<T>`; one-shot writes and refreshes are `suspend` functions. Both must be main-safe.
- Room `suspend`/`Flow` DAO methods and Retrofit `suspend` functions are already main-safe. Use `withContext(ioDispatcher)` only for blocking work you own (files, heavy parsing, large mapping).
- Writes that must survive the app closing go through WorkManager (see `../concurrency-and-data/SKILL.md`).
- Introduce a repository interface when you need a fake in tests or two implementations; a single concrete class is fine otherwise.

## Mapping at Boundaries

`TaskDto` (network, `@Serializable`) -> `TaskEntity` (Room, `@Entity`) -> `Task` (domain/UI model). Map with extension functions next to the source type; no mapper classes or frameworks.

```kotlin
fun TaskDto.toEntity() = TaskEntity(id = id, title = title.trim(), dueAtEpochMs = dueAt, done = completed)
fun TaskEntity.toModel() = Task(id = id, title = title, dueAt = Instant.ofEpochMilli(dueAtEpochMs), done = done)
```

Skip a layer of models when it is identical and stable (small apps can expose the entity). Split as soon as the API shape, persistence shape, or UI needs diverge, so backend renames do not ripple into composables.

## Error Modeling

- Catch exceptions at the boundary that can do something about them (repository or ViewModel), never in composables.
- Translate low-level errors (`IOException`, `HttpException`, `SQLiteException`) into something the UI can act on: a `Result<T>` for simple success/failure, or a sealed error type when the UI must react differently (`sealed interface SyncError { Offline; Unauthorized; Server(code) }`).
- Always rethrow `CancellationException`. `runCatching { }` swallows it; avoid it around suspend calls or rethrow explicitly.
- Do not wrap every call in `Result`. Bugs (`IllegalStateException`, NPE) should crash in debug and be reported, not shown as "Something went wrong".

## Process Death and SavedStateHandle

ViewModels survive configuration changes, not process death. Decide where each piece of state lives:

| State | Survives process death via |
| :--- | :--- |
| Persistent data (tasks, drafts that matter) | Room / DataStore |
| Small UI input (query text, selected tab, item ID) | `SavedStateHandle` in the ViewModel |
| Composable-local UI (expanded, scroll) | `rememberSaveable` |
| Derived/loaded data | Re-load from repository; never save it |

```kotlin
val query: StateFlow<String> = savedStateHandle.getStateFlow("query", "")
fun onQueryChange(q: String) { savedStateHandle["query"] = q }
```

Test it: background the app, run `adb shell am kill <package>`, reopen from Recents.

## Navigation Boundaries

- Pass IDs between destinations, never whole objects. The destination's ViewModel loads data by ID from the repository.
- Read arguments in the ViewModel from `SavedStateHandle` (with type-safe Navigation Compose routes: `savedStateHandle.toRoute<TaskDetailRoute>()`).
- Screens expose callbacks (`onTaskClick: (String) -> Unit`); only the nav graph touches `NavController`.
- In multi-module apps, each feature exposes `NavGraphBuilder.taskDetailScreen(...)` and `NavController.navigateToTaskDetail(id)`; the app module wires the graph. Navigation 3 is a newer alternative; check current docs before adopting it.

## Package Structure and Modularization

Small app (one module, package by feature):

```
com.example.tasks/
  ui/tasklist/   TaskListScreen.kt  TaskListViewModel.kt
  ui/taskdetail/ TaskDetailScreen.kt TaskDetailViewModel.kt
  data/          TaskRepository.kt  local/ (Room)  remote/ (API)
  di/            AppModule.kt
  MainActivity.kt TasksApp.kt
```

Large app (Gradle modules):

```
:app                         nav graph, Application, DI wiring
:feature:tasklist  :feature:taskdetail     UI + ViewModel per feature
:core:data  :core:database  :core:network  :core:datastore
:core:model  :core:designsystem  :core:testing
```

Features depend on `:core:*`, never on each other. Modularize when it buys something: measured build times, several teams, enforced boundaries, or dynamic delivery. Below that, packages give the same structure without Gradle overhead.

## Feature Sketch End to End

```kotlin
@Dao
interface TaskDao {
    @Query("SELECT * FROM tasks ORDER BY dueAtEpochMs")
    fun observeAll(): Flow<List<TaskEntity>>

    @Upsert
    suspend fun upsertAll(tasks: List<TaskEntity>)
}

interface TaskApi { @GET("tasks") suspend fun getTasks(): List<TaskDto> }

class TaskRepository @Inject constructor(
    private val dao: TaskDao,
    private val api: TaskApi,
) {
    fun observeTasks(): Flow<List<Task>> = dao.observeAll().map { rows -> rows.map { it.toModel() } }

    suspend fun refresh(): Result<Unit> = try {
        dao.upsertAll(api.getTasks().map { it.toEntity() })
        Result.success(Unit)
    } catch (e: IOException) {
        Result.failure(e)
    } catch (e: HttpException) {
        Result.failure(e)
    }
}

data class TaskListUiState(
    val tasks: List<Task> = emptyList(),
    val isLoading: Boolean = true,
    val isRefreshing: Boolean = false,
    val userMessage: String? = null,
)

@HiltViewModel
class TaskListViewModel @Inject constructor(private val repository: TaskRepository) : ViewModel() {
    private val isRefreshing = MutableStateFlow(false)
    private val userMessage = MutableStateFlow<String?>(null)

    val uiState: StateFlow<TaskListUiState> =
        combine(repository.observeTasks(), isRefreshing, userMessage) { tasks, refreshing, msg ->
            TaskListUiState(tasks, isLoading = false, isRefreshing = refreshing, userMessage = msg)
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), TaskListUiState())

    init { onRefresh() }

    fun onRefresh() {
        viewModelScope.launch {
            isRefreshing.value = true
            repository.refresh().onFailure { userMessage.value = "Could not refresh. Showing saved tasks." }
            isRefreshing.value = false
        }
    }

    fun onMessageShown() { userMessage.value = null }
}

@Composable
fun TaskListRoute(onTaskClick: (String) -> Unit, viewModel: TaskListViewModel = hiltViewModel()) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    TaskListScreen(state, onTaskClick, viewModel::onRefresh, viewModel::onMessageShown)
}
```

`TaskListScreen` is stateless: it takes `TaskListUiState` and lambdas, so previews and UI tests need no ViewModel. A `CancellationException` thrown by the API call is not caught above, so cancellation still propagates.

## Checklist

- [ ] Each screen has one immutable UiState and one `StateFlow` exposed via `stateIn(..., WhileSubscribed(5_000), ...)`
- [ ] Composables collect with `collectAsStateWithLifecycle()`; the stateless screen takes values + lambdas
- [ ] Every use case is reused or non-trivial; pass-through use cases deleted
- [ ] UI reads from Room (or another local source of truth) for offline-capable data
- [ ] Errors translated at the repository/ViewModel boundary; `CancellationException` not swallowed
- [ ] Process death tested; user input kept in `SavedStateHandle` or `rememberSaveable`
- [ ] Modules exist only where build time, ownership, or boundaries justify them

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Several public `StateFlow`s/`LiveData`s per screen that drift out of sync | One UiState, `combine` internal flows |
| `SharingStarted.Eagerly` everywhere | `WhileSubscribed(5_000)`; Eagerly only for state that must stay warm |
| Use case per repository method "for clean architecture" | Call the repository from the ViewModel until logic is shared or complex |
| UI merges cache and network results | Write network to Room; UI observes Room |
| `runCatching` around suspend calls | Catch specific exceptions; rethrow `CancellationException` |
| Ten Gradle modules for a 5-screen app | One module, package by feature; split when measured |
