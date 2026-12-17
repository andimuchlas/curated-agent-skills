---
name: compose-performance
description: Jetpack Compose performance guide covering the composition/layout/drawing phases and deferred state reads, stability and strong skipping, immutable collections, diagnosing recomposition with Layout Inspector and Compose compiler reports, remember and derivedStateOf, lazy list keys, backwards writes, release-only measurement, Baseline Profiles, Macrobenchmark, and R8. Use when an Android or Compose UI is janky, scrolling stutters, startup is slow, there is excessive recomposition, or when asked about Compose stability, @Stable/@Immutable, Baseline Profiles, or Macrobenchmark.
---

# Compose Performance

## Contents
- Overview
- When to Use
- Workflow
- Phases and Deferred Reads
- Stability and Strong Skipping
- Diagnosing Recomposition
- Cheap Wins
- Baseline Profiles and Macrobenchmark
- R8
- Checklist
- Pitfalls

## Overview

Compose is fast by default when built correctly; most jank comes from a few causes: measuring debug builds, reading fast-changing state too early, unstable parameters causing wide recomposition, missing lazy list keys, and no Baseline Profile. Measure in a release-like build, find the actual hot spot, fix that, and measure again.

## When to Use

- Scroll jank, slow animations, or slow cold startup reported or seen in a release build.
- Layout Inspector shows composables recomposing far more often than their data changes.
- Setting up Baseline Profiles and benchmark modules for a production app.

Not for: general screen structure (`compose-ui-patterns`), backend or data-layer latency (`architecture-and-design/concurrency-and-data`). Do not optimize a screen nobody has measured as slow.

## Workflow

1. **Reproduce in a release-like build** (`release` or a `benchmark` build type with `isDebuggable = false`, R8 on). Debug builds run without R8 and with debugging aids; their jank is not representative.
2. **Measure**: Macrobenchmark (`StartupTimingMetric`, `FrameTimingMetric`) for numbers, Perfetto/system trace with composition tracing for where time goes.
3. **Locate**: Layout Inspector recomposition counts, Compose compiler reports.
4. **Fix the top cause** using the sections below.
5. **Re-measure** with the same benchmark. Keep the benchmark to prevent regressions.

## Phases and Deferred Reads

Each frame runs three phases: **composition** (what UI), **layout** (measure and place), **drawing** (render). A state read triggers work only in the phase where it is read, and every phase after it. Reading fast-changing state (scroll offset, animation value) later in the pipeline skips earlier phases.

```kotlin
// Bad: reads scroll in composition -> recomposes every frame while scrolling
Box(Modifier.offset(y = (scrollState.value / 2).dp))

// Good: lambda modifier reads in layout phase only
Box(Modifier.offset { IntOffset(x = 0, y = scrollState.value / 2) })

// Good: graphicsLayer lambda reads in draw phase only (alpha, scale, translation, rotation)
Box(Modifier.graphicsLayer { alpha = 1f - (scrollState.value / 600f).coerceIn(0f, 1f) })

// Animated color: drawBehind instead of background(color)
val color by animateColorAsState(targetColor, label = "bg")
Box(Modifier.fillMaxSize().drawBehind { drawRect(color) })
```

Pass providers instead of values down the tree when a child needs fast-changing state: `Header(scrollProvider = { scrollState.value })`. The parent no longer reads the value, so only the child's lambda modifier reacts.

## Stability and Strong Skipping

Compose skips a recomposing composable when its parameters are unchanged. The compiler infers parameter **stability**:

- Stable: primitives, `String`, function types, enums, data classes whose properties are all `val` of stable types, types annotated `@Immutable`/`@Stable`, `kotlinx.collections.immutable` types (`ImmutableList`, `PersistentList`).
- Unstable: classes with `var` properties, `List`/`Map`/`Set` interfaces (could be mutable), classes from modules not compiled with the Compose compiler (unless configured).

**Strong skipping mode** is the default in the Compose compiler shipped with Kotlin 2.0.20 and later (check your Kotlin version). With it:
- Composables with unstable parameters are still skippable. Unstable params are compared by instance (`===`), stable params by `equals`.
- Lambdas inside composables are remembered automatically, so wrapping callbacks in `remember` is rarely needed.

What still matters under strong skipping: if your ViewModel produces a **new** `List` instance on every emission with identical content, an unstable `List` parameter fails the `===` check and recomposes. Fixes:

```kotlin
@Immutable
data class OrderUi(val id: String, val title: String, val total: String)

data class OrdersUiState(val orders: ImmutableList<OrderUi> = persistentListOf())

// in the ViewModel mapping
orders = domainOrders.map { it.toUi() }.toImmutableList()
```

- Map domain/data models to small UI models in the ViewModel; UI models are `@Immutable` data classes with `val`s.
- `@Immutable` promises the object never changes after construction. `@Stable` promises changes are observable through Compose state. Lying to the compiler causes stale UI.
- Classes from other modules (e.g. `java.time.LocalDate`, domain types in a non-Compose module) can be declared stable in a stability configuration file, set in the `composeCompiler { }` Gradle block (`stabilityConfigurationFiles` in recent plugin versions; check the docs).

## Diagnosing Recomposition

- **Layout Inspector** (Android Studio, running app): enable recomposition counts to see recompositions and skips per composable. A composable that recomposes on every scroll frame while its data is static is the target.
- **Compose compiler reports**: in the module's `build.gradle.kts`:

```kotlin
composeCompiler {
    reportsDestination = layout.buildDirectory.dir("compose_compiler")
    metricsDestination = layout.buildDirectory.dir("compose_compiler")
}
```

Build a release variant, then read `*-classes.txt` (stability of each class) and `*-composables.txt` (which composables are `restartable`/`skippable` and why a parameter is `unstable`). Enable temporarily or behind a Gradle property; do not leave it on in CI builds that do not use it.
- **Composition tracing**: add the runtime tracing artifact (`libs.androidx.compose.runtime.tracing`) to see composable names in system traces (Perfetto, Android Studio profiler).

## Cheap Wins

1. **`remember` expensive computations** keyed on their inputs: `val sorted = remember(items) { items.sortedBy { it.name } }`. Better: do the sorting in the ViewModel.
2. **`derivedStateOf` for high-frequency input, low-frequency output**:
   ```kotlin
   val showFab by remember { derivedStateOf { listState.firstVisibleItemIndex == 0 } }
   ```
   Not for every derived value: `derivedStateOf { a + b }` where the output changes as often as the input only adds overhead.
3. **Lazy lists**: stable `key = { it.id }`, `contentType` for mixed lists, no heavy work inside `items { }` (formatting dates or prices belongs in the UI model mapping). Avoid nesting scrollable containers with unbounded constraints.
4. **Avoid backwards writes**: never write to state that was already read earlier in the same composition. It forces an immediate recomposition, often in a loop.
   ```kotlin
   var count by remember { mutableIntStateOf(0) }
   Text("$count")
   count++ // backwards write: recomposes forever. Write state in callbacks or effects only.
   ```
5. **Use primitive state holders** (`mutableIntStateOf`, `mutableFloatStateOf`) for frequently updated numbers to avoid boxing.
6. **Images**: load at display size with Coil (or your existing loader), set explicit sizes, avoid decoding large bitmaps on the main thread.
7. **Keep composition free of I/O**, logging, and object allocation in hot paths.

## Baseline Profiles and Macrobenchmark

A **Baseline Profile** lists classes and methods to ahead-of-time compile at install, which typically speeds up startup and first-time scrolls noticeably. Compose libraries ship their own profiles; yours covers your app code and critical journeys.

Setup (Android Studio has a "Baseline Profile Generator" module template):
1. Add a `:baselineprofile` test module with the `androidx.baselineprofile` Gradle plugin (via version catalog alias), and in `:app` add the plugin plus `baselineProfile(project(":baselineprofile"))` and `implementation(libs.androidx.profileinstaller)`.
2. Write the generator for critical user journeys:

```kotlin
@RunWith(AndroidJUnit4::class)
class BaselineProfileGenerator {
    @get:Rule val rule = BaselineProfileRule()

    @Test
    fun generate() = rule.collect(packageName = "com.example.app") {
        pressHome()
        startActivityAndWait()
        device.findObject(By.res("feed_list"))?.fling(Direction.DOWN)
    }
}
```

For `By.res` to find Compose nodes, set `Modifier.semantics { testTagsAsResourceId = true }` near the root and `Modifier.testTag("feed_list")` on the list.
3. Generate with the plugin's Gradle task (`./gradlew :app:generateBaselineProfile`, or a variant-specific task), commit the generated profile, regenerate when critical journeys change.

**Macrobenchmark** measures the effect:

```kotlin
@get:Rule val benchmarkRule = MacrobenchmarkRule()

@Test
fun scrollFeed() = benchmarkRule.measureRepeated(
    packageName = "com.example.app",
    metrics = listOf(FrameTimingMetric()),
    compilationMode = CompilationMode.Partial(),   // compare with CompilationMode.None()
    startupMode = StartupMode.WARM,
    iterations = 10,
    setupBlock = { pressHome(); startActivityAndWait() },
) {
    device.findObject(By.res("feed_list"))?.fling(Direction.DOWN)
    device.waitForIdle()
}
```

- Startup: `StartupTimingMetric()` with `StartupMode.COLD`. Report median and P90/P95 `timeToInitialDisplayMs`, not one run.
- Run on a physical device, ideally a lower-end one, with stable conditions. Emulators give misleading numbers.
- Call `reportFullyDrawn()` (or `ReportDrawnWhen { contentLoaded }` in Compose) when real content is visible so time-to-full-display is meaningful.

## R8

```kotlin
buildTypes {
    release {
        isMinifyEnabled = true
        isShrinkResources = true
        proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
    }
}
```

- R8 shrinks, optimizes, and obfuscates; it is a large part of release-build performance. Full mode is the default in recent AGP versions.
- Add keep rules only for code accessed by reflection that libraries do not already cover with consumer rules. Broad `-keep class com.example.** { *; }` rules defeat optimization.
- Test the minified release build (UI tests or a smoke run) before shipping; R8 issues surface only there.

## Checklist

- [ ] Performance judged only on release-like, minified builds on a real device.
- [ ] Fast-changing state read in lambda modifiers (`offset { }`, `graphicsLayer { }`, `drawBehind { }`).
- [ ] UI models are immutable; collections are `ImmutableList` or stable instances across emissions.
- [ ] Compiler reports checked for unexpected unstable params on hot composables.
- [ ] Lazy lists have keys and content types; no heavy work in item lambdas.
- [ ] No backwards writes; no I/O in composition.
- [ ] Baseline Profile generated for startup and main scroll journeys; Macrobenchmark guards them.
- [ ] R8 and resource shrinking enabled for release.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Measuring jank in a debug build | Release/benchmark build type, physical device |
| `Modifier.offset(y = scroll.dp)` / `alpha(animated)` | `offset { }` / `graphicsLayer { }` |
| `List<T>` rebuilt every emission | `ImmutableList`, `distinctUntilChanged`, stable UI models |
| `@Stable`/`@Immutable` on classes that mutate | Make them truly immutable or remove the annotation |
| `derivedStateOf` everywhere | Only when output changes less often than input |
| Sorting/formatting inside composables | Do it in the ViewModel mapping |
| No Baseline Profile in a production app | Generate one with `BaselineProfileRule` |
| Over-broad keep rules | Narrow, reflection-specific rules |
