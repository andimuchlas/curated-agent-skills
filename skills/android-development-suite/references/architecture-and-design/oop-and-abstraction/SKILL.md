---
name: oop-and-abstraction
description: Guides object-oriented design in idiomatic Kotlin for Android, covering encapsulation, SOLID with Kotlin examples, choosing interface vs abstract class vs sealed type vs function type vs plain class, composition and delegation, singletons (object vs DI scope, lazy init, double-checked locking), stable/frozen abstractions, immutability for Compose, Android design patterns, and over-abstraction smells. Use when designing classes or interfaces, applying SOLID, choosing an abstraction, writing a singleton, deciding whether an interface is needed, making state immutable, or reviewing Kotlin code for over-engineering.
---

# OOP and Abstraction in Kotlin for Android

## Contents
- Overview
- When to Use (and NOT)
- Encapsulation
- SOLID in Kotlin
- Choosing an Abstraction
- Composition over Inheritance
- Singletons Done Right
- Frozen Abstractions: Stability
- Frozen Objects: Immutability
- Patterns That Matter on Android
- Over-Abstraction Smells
- Pitfalls

## Overview

Kotlin gives you sealed types, data classes, function types, delegation, and default arguments, which replace much classic OOP ceremony. Good design here means small public surfaces, immutable data, and abstractions placed only at real seams (module boundaries, test boundaries, multiple implementations). Duplication is cheaper than the wrong abstraction.

## When to Use (and NOT)

Use when designing a class hierarchy, deciding whether to introduce an interface, writing shared state, or reviewing code that feels heavy.

Do NOT use SOLID as a checklist that every class must visibly satisfy. A 40-line concrete class with no interface is often the correct design.

## Encapsulation

```kotlin
class Cart {
    private val _items = mutableListOf<CartItem>()
    val items: List<CartItem> get() = _items.toList()   // snapshot, not a mutable view
    var discount: Discount = Discount.None
        private set

    fun add(item: CartItem) { require(item.quantity > 0); _items += item }
}
```

- Default to `private`; widen only when a caller needs it.
- `internal` hides implementation classes inside a Gradle module: expose `TaskRepository` publicly, keep `OfflineFirstTaskRepository` and DAOs `internal`.
- In ViewModels: `private val _state = MutableStateFlow(...)` and `val state: StateFlow<...> = _state.asStateFlow()`.
- Validate in constructors/`init` (`require`) so invalid objects cannot exist.

## SOLID in Kotlin

| Principle | Kotlin/Android reading | Example |
| :--- | :--- | :--- |
| Single responsibility | One reason to change | ViewModel holds screen state; it does not parse JSON or build SQL |
| Open/closed | Extend by adding, not editing | New payment method = new `PaymentMethod` subclass + one `when` branch the compiler forces |
| Liskov substitution | Implementations honor the contract | A `FakeTaskRepository` emits like the real one (Flow that updates on write), not a static list |
| Interface segregation | Small, role-based interfaces | `TaskReader` / `TaskWriter` only if callers really differ; otherwise one interface |
| Dependency inversion | Depend on what you own at a seam | `:feature` depends on `TaskRepository` interface in `:core:data`, not on Retrofit |

```kotlin
// Open/closed with a sealed hierarchy: adding a type forces every `when` to be updated
sealed interface PaymentMethod {
    data class Card(val last4: String) : PaymentMethod
    data class Wallet(val provider: String) : PaymentMethod
}
fun PaymentMethod.label() = when (this) {
    is PaymentMethod.Card -> "Card ending $last4"
    is PaymentMethod.Wallet -> provider
}
```

## Choosing an Abstraction

| Need | Choose | Why |
| :--- | :--- | :--- |
| Closed set of variants known at compile time (states, results, events) | `sealed interface` / `sealed class` | Exhaustive `when`, no default branch |
| Several unrelated implementations, swappable or faked | `interface` | Contract only, multiple inheritance OK |
| Shared state or template logic across subclasses you control | `abstract class` | Rare; consider composition first |
| One behavior varying per call site (comparator, formatter, callback) | Function type `(T) -> R` or `fun interface` | No class needed |
| One implementation, no test seam, no module boundary | Plain `class` | Add an interface later in one refactor |
| Pure data | `data class` / `value class` | Equality, `copy`, no identity games |

Use `sealed class` over `sealed interface` only when variants share constructor state.

## Composition over Inheritance

Inheritance couples to the parent's internals. Prefer holding a collaborator, and use class delegation (`by`) to reuse an interface implementation:

```kotlin
class LoggingTaskRepository(
    private val delegate: TaskRepository,
    private val logger: Logger,
) : TaskRepository by delegate {
    override suspend fun refresh(): Result<Unit> =
        delegate.refresh().also { logger.log("refresh: ${it.isSuccess}") }
}
```

Avoid `BaseViewModel`/`BaseFragment` hierarchies that accumulate unrelated helpers; extract a collaborator or an extension function instead.

## Singletons Done Right

| Kind | Use for |
| :--- | :--- |
| Kotlin `object` | Stateless utilities, constants, pure functions, `Json` configuration |
| DI-scoped `@Singleton` | Anything with state, I/O, or a `Context`: database, HTTP client, caches, session |

A global `object` holding mutable state or a `Context` cannot be replaced in tests, leaks state between tests, and leaks Activities when it captures one. Let DI own the instance; the class stays an ordinary class with a constructor.

- Lazy, thread-safe init: `val parser by lazy { ExpensiveParser() }` (default mode is synchronized).
- Double-checked locking only when there is no DI and the instance needs a runtime argument, e.g. a Room database in a non-Hilt app:

```kotlin
companion object {
    @Volatile private var instance: AppDatabase? = null

    fun get(context: Context): AppDatabase = instance ?: synchronized(this) {
        instance ?: Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "app.db")
            .build().also { instance = it }
    }
}
```

With Hilt, this becomes a `@Provides @Singleton` function and the companion goes away.

## Frozen Abstractions: Stability

"Freeze" the abstractions others depend on; keep everything else free to change.

- **Stable Dependencies Principle:** depend in the direction of stability. Features depend on `:core:*`; core never depends on features.
- **Stable Abstractions Principle:** the more depended-upon a module is, the more abstract and small it should be. `:core:model` and repository interfaces are stable; implementations change freely behind them.
- Keep core interfaces small. Every method is a promise to every implementation and fake.
- Do not change a published interface casually. Add a new method with a default implementation, or a new interface, instead of changing signatures; deprecate with `@Deprecated(replaceWith = ...)` before removal.
- No speculative interfaces: an interface with one implementation is justified only at a module boundary or a test seam (you actually write a fake). Otherwise use the class; extracting an interface later is a mechanical refactor.

## Frozen Objects: Immutability

- `val` over `var`; data classes with `copy` for state changes: `state.copy(isLoading = false)`.
- `List`/`Map` in Kotlin are read-only views, not immutable. Do not cast back to `MutableList`. For guaranteed immutability use `kotlinx.collections.immutable` (`ImmutableList`, `persistentListOf()`).
- Compose: classes from other modules or with `List` fields may be treated as unstable. Annotate with `@Immutable` (never changes after construction) or `@Stable` (changes are observable via snapshot state) only when the promise is true, or use a stability configuration file. Strong skipping changes how much this matters; check current Compose compiler docs.
- Kotlin/Native once had a "freeze" memory model requiring objects shared across threads to be frozen. It was replaced by the new memory manager and `freeze()` is deprecated; on Android/JVM it never applied. Ignore old KMP advice that mentions it.

## Patterns That Matter on Android

| Pattern | Kotlin form |
| :--- | :--- |
| Repository | Class owning one data type; Flow reads, suspend writes |
| Factory | `@AssistedFactory`, a companion `fun create(...)`, or a top-level function |
| Strategy | Function type parameter or small `fun interface`, selected by `when` |
| Adapter / Mapper | Extension functions: `fun TaskDto.toEntity()` |
| Observer | `Flow` / `StateFlow`; no hand-rolled listener lists |
| State machine | Sealed interface + pure `reduce(state, event): State` |
| Builder | Named and default arguments; `copy`; DSL only for genuinely nested config |

```kotlin
sealed interface Upload {
    data object Idle : Upload
    data class InProgress(val percent: Int) : Upload
    data class Failed(val reason: String) : Upload
    data object Done : Upload
}
sealed interface UploadEvent {
    data class Progress(val percent: Int) : UploadEvent
    data class Error(val reason: String) : UploadEvent
    data object Finished : UploadEvent
}
fun Upload.on(event: UploadEvent): Upload = when (event) {
    is UploadEvent.Progress -> if (this is Upload.Done) this else Upload.InProgress(event.percent)
    is UploadEvent.Error -> Upload.Failed(event.reason)
    UploadEvent.Finished -> Upload.Done
}
```

## Over-Abstraction Smells

- `FooRepository` + `FooRepositoryImpl` + `FooDataSource` + `FooDataSourceImpl` for one HTTP call and no tests.
- Use cases that only forward to one repository method.
- Generic `BaseRepository<T, ID>` or `BaseUseCase<In, Out>` that every class must bend to fit.
- Mapper classes injected via DI where an extension function works.
- `Manager`, `Helper`, `Util` classes with unrelated methods.
- Interfaces named `IThing` with one implementation and no fake.
- A change to one feature touching five files of pass-through layers.

The fix is usually deletion: inline the layer, run the tests, and keep it out until a second use appears.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| `object` holding `Context` or mutable cache | DI-scoped class with `@ApplicationContext` |
| Exposing `MutableStateFlow`/`MutableList` publicly | Private mutable, public read-only (`asStateFlow()`, copy) |
| Deep inheritance (`BaseActivity` -> `BaseAuthActivity` -> ...) | Composition, delegation, extension functions |
| Changing a core interface signature, breaking every module and fake | Add a defaulted method or new interface; deprecate old |
| `@Immutable` on a class with `var` or mutable collections | Make it truly immutable, or drop the annotation |
| `else ->` branch on a sealed `when` | Remove it so new variants cause compile errors |
| Interface "for testability" that no test fakes | Use the concrete class |
