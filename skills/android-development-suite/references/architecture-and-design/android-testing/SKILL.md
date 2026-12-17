---
name: android-testing
description: Builds an Android test strategy with Kotlin, covering the test pyramid, ViewModel unit tests with fakes and kotlinx-coroutines-test (runTest, StandardTestDispatcher, MainDispatcherRule), Turbine for Flow, repository tests with in-memory Room, Compose UI tests, Hilt instrumented tests, screenshot testing options, what to test and what to skip, and CI with Gradle and managed devices. Use when writing or reviewing Android tests, testing a ViewModel, coroutines, Flow, Room, or Compose UI, setting up Hilt tests, choosing fakes vs mocks, or running tests in CI.
---

# Android Testing

## Contents
- Overview
- When to Use (and NOT)
- Test Pyramid
- Fakes over Mocks
- ViewModel Unit Tests with Coroutines
- Testing Flows with Turbine
- Repository and Room Tests
- Compose UI Tests
- Hilt Instrumented Tests
- Screenshot Tests
- What to Test (and What Not)
- CI
- Pitfalls

## Overview

Most value comes from fast JVM tests of ViewModels and repositories using fakes, plus a few UI tests on critical flows. The architecture in `../app-architecture/SKILL.md` (stateless screens, injected dependencies and dispatchers) is what makes this cheap. If a test is hard to write, fix the design first.

## When to Use (and NOT)

Use when adding tests to a feature, setting up coroutine/Flow testing, or deciding what belongs in unit vs instrumented tests.

Do NOT chase coverage numbers, test framework code (Compose, Room internals, Hilt wiring), or build an end-to-end suite before the unit layer exists.

## Test Pyramid

| Level | Runs on | Speed | Use for | Share |
| :--- | :--- | :--- | :--- | :--- |
| Local unit (`src/test`) | JVM | ms | ViewModels, use cases, repositories with fakes, mappers, reducers | Most |
| Local with Robolectric | JVM + Android shims | ~s | Room in-memory, Compose UI, code needing `Context` | Some |
| Instrumented (`src/androidTest`) | Device/emulator | s-min | Critical user flows, Hilt wiring, migrations on real SQLite | Few |

## Fakes over Mocks

A fake is a small working implementation with in-memory state. It behaves like the real thing (Flows update on writes), so tests check outcomes, not call sequences. The interface exists because this fake exists, which is the legitimate reason for it.

```kotlin
class FakeTaskRepository : TaskRepository {
    private val tasks = MutableStateFlow<List<Task>>(emptyList())
    var refreshResult: Result<Unit> = Result.success(Unit)

    override fun observeTasks(): Flow<List<Task>> = tasks
    override suspend fun refresh(): Result<Unit> = refreshResult
    fun setTasks(list: List<Task>) { tasks.value = list }
}
```

Put shared fakes in a `:core:testing` module (or `src/testFixtures`) so features reuse them. Use a mocking library (MockK, Mockito) only for third-party types you cannot fake, and avoid `verify` on internal calls.

## ViewModel Unit Tests with Coroutines

`viewModelScope` uses `Dispatchers.Main`, which does not exist on the JVM. Replace it with a rule:

```kotlin
class MainDispatcherRule(
    val testDispatcher: TestDispatcher = StandardTestDispatcher(),
) : TestWatcher() {
    override fun starting(description: Description) = Dispatchers.setMain(testDispatcher)
    override fun finished(description: Description) = Dispatchers.resetMain()
}
```

`runTest` shares the scheduler of a `TestDispatcher` set as Main, so `advanceUntilIdle()` drives both. Pass the same scheduler to injected dispatchers: `StandardTestDispatcher(testScheduler)`.

```kotlin
class TaskListViewModelTest {
    @get:Rule val mainDispatcherRule = MainDispatcherRule()
    private val repository = FakeTaskRepository()

    @Test
    fun refreshFails_keepsCachedTasks_andShowsMessage() = runTest {
        repository.setTasks(listOf(task(id = "1")))
        repository.refreshResult = Result.failure(IOException())
        val viewModel = TaskListViewModel(repository)

        // stateIn(WhileSubscribed) needs a subscriber
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) { viewModel.uiState.collect() }
        advanceUntilIdle()

        val state = viewModel.uiState.value
        assertEquals(listOf("1"), state.tasks.map { it.id })
        assertFalse(state.isRefreshing)
        assertNotNull(state.userMessage)
    }
}
```

- `StandardTestDispatcher` queues coroutines until the scheduler advances (`advanceUntilIdle()`, `runCurrent()`), so you can assert intermediate states. `UnconfinedTestDispatcher` runs eagerly; good for collectors.
- `delay` is skipped in virtual time; debounce and timeouts test instantly.
- `backgroundScope` is cancelled automatically at the end of `runTest`.
- Never use `Thread.sleep` or real dispatchers in unit tests.

## Testing Flows with Turbine

Use Turbine (`libs.turbine`) when the sequence of emissions matters:

```kotlin
@Test
fun search_emitsResultsForLatestQuery() = runTest {
    val viewModel = SearchViewModel(FakeSearchRepository(results = mapOf("milk" to listOf(task("1")))))
    viewModel.results.test {
        assertEquals(emptyList<Task>(), awaitItem())
        viewModel.onQueryChange("milk")
        assertEquals(listOf("1"), awaitItem().map { it.id })
        cancelAndIgnoreRemainingEvents()
    }
}
```

`awaitItem()`, `expectNoEvents()`, `awaitError()`, `expectMostRecentItem()` cover most cases. For a single final state, reading `.value` (as above) is simpler than Turbine.

## Repository and Room Tests

```kotlin
@RunWith(AndroidJUnit4::class)   // Robolectric locally, or instrumented
class TaskDaoTest {
    private lateinit var db: AppDatabase
    private lateinit var dao: TaskDao

    @Before fun setUp() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java).build()
        dao = db.taskDao()
    }
    @After fun tearDown() = db.close()

    @Test fun upsert_emitsUpdatedList() = runTest {
        dao.observeAll().test {
            assertEquals(emptyList<TaskEntity>(), awaitItem())
            dao.upsertAll(listOf(taskEntity(id = "1")))
            assertEquals(listOf("1"), awaitItem().map { it.id })
            cancelAndIgnoreRemainingEvents()
        }
    }
}
```

- Test repositories with a fake or in-memory DAO plus a fake API: offline-first behavior, error translation, mapping.
- Test migrations with `MigrationTestHelper` against exported schemas (instrumented, real SQLite).
- Room's Flow invalidation runs on its own executor, so these tests use real time; Turbine's default timeout handles it.

## Compose UI Tests

Test the stateless screen with a fixed state; no ViewModel needed.

```kotlin
class TaskListScreenTest {
    @get:Rule val composeRule = createComposeRule()

    @Test fun showsTasks_andRefreshInvokesCallback() {
        var refreshed = false
        composeRule.setContent {
            TaskListScreen(
                state = TaskListUiState(tasks = listOf(task(id = "1", title = "Buy milk")), isLoading = false),
                onTaskClick = {}, onRefresh = { refreshed = true }, onMessageShown = {},
            )
        }
        composeRule.onNodeWithText("Buy milk").assertIsDisplayed()
        composeRule.onNodeWithContentDescription("Refresh").performClick()
        assertTrue(refreshed)
    }
}
```

- Find nodes the way users and accessibility services do: `onNodeWithText`, `onNodeWithContentDescription`, `hasClickAction()`. Use `Modifier.testTag` only when no meaningful semantics exist (e.g. a specific list container).
- `createAndroidComposeRule<MainActivity>()` when you need the real Activity; `composeRule.waitUntil { ... }` for async conditions.
- Compose tests run on Robolectric too, which keeps them in the fast local suite.

## Hilt Instrumented Tests

```kotlin
class HiltTestRunner : AndroidJUnitRunner() {
    override fun newApplication(cl: ClassLoader?, name: String?, context: Context?): Application =
        super.newApplication(cl, HiltTestApplication::class.java.name, context)
}
// android { defaultConfig { testInstrumentationRunner = "com.example.HiltTestRunner" } }

@HiltAndroidTest
class TaskFlowTest {
    @get:Rule(order = 0) val hiltRule = HiltAndroidRule(this)
    @get:Rule(order = 1) val composeRule = createAndroidComposeRule<MainActivity>()

    @Test fun addTask_appearsInList() { /* drive UI; fakes installed via @TestInstallIn */ }
}
```

Replace real modules with `@TestInstallIn` (whole source set) or `@BindValue` (one class). Details in `../dependency-injection/SKILL.md`. Keep these few: one per critical flow.

## Screenshot Tests

Options to evaluate (check current docs for setup and maturity): **Roborazzi** (Robolectric-based, JVM), **Paparazzi** (layoutlib, JVM, no emulator), and Google's **Compose Preview Screenshot Testing** (AGP plugin, renders `@Preview`s; experimental). Use them for design-system components and key screens in light/dark and large font. Record goldens on CI's environment, review diffs in PRs, and do not snapshot every screen.

## What to Test (and What Not)

Test: ViewModel state transitions (loading, success, error, retry), repository logic (offline-first, error translation, sync rules), reducers and mappers with edge cases, DAO queries and migrations, critical UI flows (sign-in, checkout, core create/edit).

Skip: data class getters, framework behavior, Hilt bindings one by one, private functions directly, `verify(mock).foo()` call order, previews duplicated as UI tests.

## CI

```bash
./gradlew testDebugUnitTest lintDebug          # every PR: JVM tests, Robolectric, lint
./gradlew connectedDebugAndroidTest            # needs a running emulator/device
```

Gradle Managed Devices define emulators in `testOptions { managedDevices { ... } }` and run them with a generated task (e.g. `./gradlew pixel6api34DebugAndroidTest`); the DSL has changed across AGP versions, so check current docs. Run instrumented tests on merge or nightly if they are slow, and keep them deterministic: disable animations, no real network.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| `Module with the Main dispatcher had failed to initialize` | `MainDispatcherRule` with `Dispatchers.setMain` |
| `uiState.value` stuck at initial value | Collect it in `backgroundScope` (WhileSubscribed needs a subscriber) |
| Injected `Dispatchers.IO` makes tests flaky | Inject `StandardTestDispatcher(testScheduler)` |
| Mocks that verify every call break on refactor | Fakes, assert on state |
| UI tests depend on `testTag`s everywhere | Semantics matchers; tags only as last resort |
| Instrumented test for logic that runs on the JVM | Move to `src/test` |
| Screenshot goldens recorded on dev machines | Record and compare on CI's environment |
