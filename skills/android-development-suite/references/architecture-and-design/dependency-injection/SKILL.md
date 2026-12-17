---
name: dependency-injection
description: Sets up dependency injection for Android apps, covering constructor injection, manual DI with an AppContainer, Hilt (entry points, @HiltViewModel, modules, @Binds vs @Provides, components and scopes, qualifiers, dispatchers, assisted injection, EntryPoint), Hilt test replacement, and Koin as an alternative. Use when adding or reviewing Hilt, dependency injection, DI modules, singletons, scopes, qualifiers, injecting a ViewModel or dispatcher, leaking Context, or replacing dependencies in tests.
---

# Dependency Injection on Android

## Contents
- Overview
- When to Use (and NOT)
- Constructor Injection First
- Manual DI for Small Apps
- Hilt Setup
- Modules: @Binds vs @Provides
- Components and Scopes
- Qualifiers and Dispatchers
- Context
- Assisted Injection
- EntryPoint for Classes Hilt Does Not Create
- Testing
- Alternatives
- Checklist
- Pitfalls

## Overview

DI means a class receives its dependencies instead of building them. That buys three things: tests can pass fakes, implementations can be swapped (debug vs release, fake vs real backend), and object lifetimes match Android lifecycles. A framework is optional; the pattern is not.

## When to Use (and NOT)

Use when wiring repositories, data sources, ViewModels, dispatchers, or when tests cannot replace a dependency.

Do NOT add Hilt to a prototype or a two-screen app that a 30-line `AppContainer` serves. Do NOT create a module, interface, and qualifier for every class: most classes need only an `@Inject constructor`.

## Constructor Injection First

```kotlin
class TaskRepository @Inject constructor(
    private val dao: TaskDao,
    private val api: TaskApi,
    @IoDispatcher private val io: CoroutineDispatcher,
)
```

- Dependencies are `private val` constructor parameters. No service locators, no `lateinit var` field injection in your own classes.
- A class with `@Inject constructor` needs no module entry. Modules are only for interfaces and types you do not own.
- If a constructor has more than ~6 dependencies, the class is doing too much; split it.

## Manual DI for Small Apps

```kotlin
class AppContainer(context: Context) {
    private val db = Room.databaseBuilder(context, AppDatabase::class.java, "app.db").build()
    private val api: TaskApi = createTaskApi(BuildConfig.API_URL)   // your Retrofit builder

    val taskRepository: TaskRepository by lazy { TaskRepository(db.taskDao(), api, Dispatchers.IO) }
}

class TasksApp : Application() {
    val container by lazy { AppContainer(this) }
}

class TaskListViewModel(private val repository: TaskRepository) : ViewModel() {
    companion object {
        val Factory = viewModelFactory {
            initializer {
                val app = this[ViewModelProvider.AndroidViewModelFactory.APPLICATION_KEY] as TasksApp
                TaskListViewModel(app.container.taskRepository)
            }
        }
    }
}
// In Compose: val vm: TaskListViewModel = viewModel(factory = TaskListViewModel.Factory)
```

Move to Hilt when the container grows feature sub-containers, scoped lifetimes, or per-test replacement becomes painful. The constructors do not change, so the migration is cheap.

## Hilt Setup

Gradle (aliases from `libs.versions.toml`): plugins `libs.plugins.hilt` and `libs.plugins.ksp`; dependencies `implementation(libs.hilt.android)`, `ksp(libs.hilt.compiler)`, and the Hilt Compose artifact for `hiltViewModel()` (its package has moved between releases; check current docs). Prefer KSP over kapt.

```kotlin
@HiltAndroidApp
class TasksApp : Application()

@AndroidEntryPoint
class MainActivity : ComponentActivity() { /* setContent { AppNavHost() } */ }

@HiltViewModel
class TaskListViewModel @Inject constructor(
    private val repository: TaskRepository,
    private val savedStateHandle: SavedStateHandle,   // provided automatically
) : ViewModel()

@Composable
fun TaskListRoute(viewModel: TaskListViewModel = hiltViewModel()) { /* ... */ }
```

`hiltViewModel()` scopes the ViewModel to the current navigation back stack entry when called inside a `NavHost` destination.

## Modules: @Binds vs @Provides

```kotlin
@Module @InstallIn(SingletonComponent::class)
abstract class DataModule {
    @Binds abstract fun bindTaskRepository(impl: OfflineFirstTaskRepository): TaskRepository
}

@Module @InstallIn(SingletonComponent::class)
object NetworkModule {
    @Provides @Singleton   // OkHttpClient and Json come from other @Provides functions
    fun provideTaskApi(client: OkHttpClient, json: Json): TaskApi = Retrofit.Builder()
        .baseUrl(BuildConfig.API_URL)
        .client(client)
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
        .build()
        .create(TaskApi::class.java)
}
```

| Use | When | Shape |
| :--- | :--- | :--- |
| `@Binds` | Interface -> your implementation that has `@Inject constructor` | `abstract fun` in an abstract class or interface; no body, generates less code |
| `@Provides` | Third-party types, builders (Retrofit, Room, OkHttp), values needing setup | Function with body in an `object` |

## Components and Scopes

| Component | Scope annotation | Lives as long as |
| :--- | :--- | :--- |
| `SingletonComponent` | `@Singleton` | Application process |
| `ActivityRetainedComponent` | `@ActivityRetainedScoped` | Activity, surviving configuration changes |
| `ViewModelComponent` | `@ViewModelScoped` | One ViewModel |
| `ActivityComponent` | `@ActivityScoped` | Activity instance (recreated on rotation) |
| `FragmentComponent` / `ViewComponent` / `ServiceComponent` | `@FragmentScoped` / `@ViewScoped` / `@ServiceScoped` | That Android object |

Rule: **unscoped by default.** An unscoped binding gives a new instance per injection, which is cheap and stateless-safe. Scope only when the object holds shared mutable state (an in-memory cache, a session) or is expensive to create (OkHttpClient, Room database, Retrofit). A scope keeps the object alive for the component's lifetime, so an unneeded `@Singleton` is a memory and correctness cost, not a free optimization.

A scoped type can only be injected into the same or a child component. `@ActivityScoped` things cannot go into a ViewModel.

## Qualifiers and Dispatchers

```kotlin
@Qualifier @Retention(AnnotationRetention.BINARY) annotation class IoDispatcher
@Qualifier @Retention(AnnotationRetention.BINARY) annotation class DefaultDispatcher
@Qualifier @Retention(AnnotationRetention.BINARY) annotation class ApplicationScope

@Module
@InstallIn(SingletonComponent::class)
object CoroutinesModule {
    @Provides @IoDispatcher fun provideIo(): CoroutineDispatcher = Dispatchers.IO
    @Provides @DefaultDispatcher fun provideDefault(): CoroutineDispatcher = Dispatchers.Default

    @Provides @Singleton @ApplicationScope
    fun provideAppScope(@DefaultDispatcher d: CoroutineDispatcher): CoroutineScope =
        CoroutineScope(SupervisorJob() + d)
}
```

Inject dispatchers instead of hard-coding `Dispatchers.IO` so tests can pass a `TestDispatcher`. Use qualifiers only when two bindings share a type; do not invent them for single bindings.

## Context

- Need a `Context` in a singleton? Inject `@ApplicationContext context: Context`. It lives as long as the process.
- Never store an Activity (or `@ActivityContext`) in a `@Singleton` or ViewModel; it leaks the whole Activity after rotation.
- Prefer injecting what you need from the Context (a `DataStore`, `ConnectivityManager`) over the Context itself.

## Assisted Injection

For objects that need runtime values plus injected dependencies:

```kotlin
class TaskExporter @AssistedInject constructor(
    @Assisted private val taskId: String,
    private val repository: TaskRepository,
) {
    @AssistedFactory
    interface Factory { fun create(taskId: String): TaskExporter }
}
// Inject TaskExporter.Factory, then factory.create(id)
```

ViewModels: navigation arguments are already in `SavedStateHandle`, so most ViewModels need no assisted injection. Hilt also supports assisted ViewModels (`@HiltViewModel(assistedFactory = ...)` with `hiltViewModel(creationCallback = ...)`); verify the exact API against current Hilt docs before using it. WorkManager workers use `@HiltWorker` with `@AssistedInject` and a `HiltWorkerFactory`.

## EntryPoint for Classes Hilt Does Not Create

Content providers, some library callbacks, or legacy code cannot use constructor injection:

```kotlin
@EntryPoint @InstallIn(SingletonComponent::class)
interface WidgetEntryPoint { fun taskRepository(): TaskRepository }

val repo = EntryPointAccessors.fromApplication(context, WidgetEntryPoint::class.java).taskRepository()
```

Use sparingly; it is a service locator.

## Testing

- **Pure unit tests:** no Hilt. Construct the class with fakes: `TaskListViewModel(FakeTaskRepository())`. This is the main payoff of constructor injection.
- **Instrumented/Robolectric tests with Hilt:** annotate with `@HiltAndroidTest`, add `@get:Rule val hiltRule = HiltAndroidRule(this)`, call `hiltRule.inject()`, and run with `HiltTestApplication` (custom `AndroidJUnitRunner` for instrumented tests, `@Config(application = HiltTestApplication::class)` for Robolectric).

```kotlin
@Module
@TestInstallIn(components = [SingletonComponent::class], replaces = [DataModule::class])
abstract class FakeDataModule {
    @Binds abstract fun bindRepo(fake: FakeTaskRepository): TaskRepository
}

@HiltAndroidTest
class TaskListScreenTest {
    @get:Rule(order = 0) val hiltRule = HiltAndroidRule(this)
    @BindValue @JvmField val repository: TaskRepository = FakeTaskRepository()
}
```

`@TestInstallIn` replaces a module for every test in the source set; `@BindValue` (with `@UninstallModules` if the binding already exists) replaces one binding in one test class.

## Alternatives

- **Koin:** a runtime-resolved DSL (`module { single { ... }; viewModel { ... } }`). Simpler setup, no annotation processing, Kotlin Multiplatform friendly. Trade-off: missing bindings fail at runtime, not compile time; add Koin's module verification test to CI.
- **kotlin-inject** and **Metro:** compile-time DI for Kotlin and KMP projects. Evaluate against current docs if Hilt's Android-only scope is a problem.

## Checklist

- [ ] Every class you own uses `@Inject constructor`; no field injection outside Android entry points
- [ ] `@Binds` for interface -> impl; `@Provides` only for third-party or builder types
- [ ] Scopes applied only to shared mutable state or expensive objects
- [ ] Dispatchers and app-wide `CoroutineScope` injected via qualifiers
- [ ] Unit tests construct classes directly with fakes; Hilt tests replace modules with `@TestInstallIn`

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| `@Singleton` on every class | Remove; scope only state holders and expensive objects |
| Interface + module for a class with one implementation and no fake | Inject the concrete class |
| `Dispatchers.IO` hard-coded in repositories | Inject `@IoDispatcher CoroutineDispatcher` |
| Activity stored in a singleton | `@ApplicationContext`, or pass the Activity per call |
| Unit tests spinning up Hilt | Construct with fakes; Hilt only for integration/UI tests |
