---
name: compose-ui-patterns
description: Core Jetpack Compose patterns for building screens, covering state hoisting with Route/Screen split, remember vs rememberSaveable, slot APIs, Modifier conventions, side effects (LaunchedEffect, DisposableEffect, rememberUpdatedState, derivedStateOf, snapshotFlow), one-off events as state, LazyColumn keys, previews, and type-safe Navigation Compose. Use when writing or reviewing an Android UI, Compose screen, composable API, ViewModel-to-UI wiring, side effect, LazyColumn, @Preview, or Compose navigation.
---

# Compose UI Patterns

## Contents
- Overview
- When to Use
- Screen Structure: Route and Screen
- State: remember, rememberSaveable, Hoisting
- Composable API Conventions
- Side Effects
- One-off Events
- Lists
- Previews
- Type-safe Navigation
- Checklist
- Pitfalls

## Overview

Compose UI is a function of state. Keep composables small and stateless, hoist state to the lowest common owner, and let one screen-level entry point connect the ViewModel. Most Compose bugs come from state owned in the wrong place or side effects started in the wrong scope.

## When to Use

- Building a screen or reusable component, wiring a ViewModel `StateFlow` to the UI, or handling navigation/snackbars after an action.
- Reviewing composables for testability, previewability, and correct effect usage.

Not for: theming and color (`material3-design-system`), tablet layouts and accessibility (`adaptive-and-accessible-ux`), recomposition tuning (`compose-performance`), ViewModel/repository design (`architecture-and-design/app-architecture`).

## Screen Structure: Route and Screen

Split each screen in two:

```kotlin
@Composable
fun ProfileRoute(
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: ProfileViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    ProfileScreen(uiState = uiState, onEvent = viewModel::onEvent, onBack = onBack, modifier = modifier)
}

@Composable
fun ProfileScreen(
    uiState: ProfileUiState,
    onEvent: (ProfileEvent) -> Unit,
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
) { /* pure UI: no ViewModel, no repositories, no Context lookups for data */ }
```

- `XxxRoute` knows about the ViewModel and navigation callbacks. `XxxScreen` takes plain state and lambdas, so it is previewable and testable with `createComposeRule()`.
- Use `collectAsStateWithLifecycle()` (`lifecycle-runtime-compose`), not `collectAsState()`, so collection stops in the background. Never pass the ViewModel to child composables.
- `onEvent: (ProfileEvent) -> Unit` with a sealed `ProfileEvent` scales better than ten separate lambdas on large screens; separate lambdas read better on small ones. Pick one style per project.

## State: remember, rememberSaveable, Hoisting

| Need | Use |
| :--- | :--- |
| UI element state that can be lost on config change (pressed, expanded animation) | `remember { mutableStateOf(...) }` |
| UI element state that must survive rotation and process death (text field input, selected tab, scroll in some cases) | `rememberSaveable { mutableStateOf(...) }` |
| Screen/business state (loaded data, form validation, loading flags) | ViewModel `StateFlow<UiState>` |
| Complex UI-only logic shared by several composables | A plain state holder class + `rememberXxxState()` factory |

Hoisting rule: a composable that reads state should not also own it unless nothing above needs it. Pass `value` down and `onValueChange` up, as in `SearchField(query: String, onQueryChange: (String) -> Unit, modifier: Modifier = Modifier)`.

`rememberSaveable` only stores `Bundle`-compatible types; for custom types use `@Parcelize` or a custom `Saver`. Keep saved data small.

## Composable API Conventions

1. **Naming.** Composables that emit UI are PascalCase nouns (`ProfileHeader`). Composables that return a value are camelCase (`rememberPagerState`). Event lambdas are `onXxx` in present tense (`onClick`, `onValueChange`, `onDismissRequest`).
2. **Parameter order.** Required params, then `modifier: Modifier = Modifier` as the first optional param, then other optional params, then a trailing `content` lambda if any.
3. **Modifier applied once, to the root.** Do not apply the caller's `modifier` to inner children, and do not chain it twice. Internal modifiers come after it: `modifier.padding(16.dp)`.
4. **Slot APIs** instead of many configuration flags:

```kotlin
@Composable
fun SectionCard(
    title: @Composable () -> Unit,
    modifier: Modifier = Modifier,
    actions: @Composable RowScope.() -> Unit = {},
    content: @Composable ColumnScope.() -> Unit,
) {
    Card(modifier = modifier) {
        Column(Modifier.padding(16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.weight(1f)) { title() }
                actions()
            }
            content()
        }
    }
}
```

Slots let callers pass any composable (text, icon, badge) without the component growing a `showIcon`/`iconRes`/`iconTint` parameter set.

## Side Effects

| API | Use when | Avoid |
| :--- | :--- | :--- |
| `LaunchedEffect(key)` | Run a suspend task tied to the composable's lifetime; restarts when `key` changes | `LaunchedEffect(Unit)` when the work depends on a changing value |
| `DisposableEffect(key)` | Register/unregister listeners (lifecycle observer, broadcast receiver, sensor) | Work without cleanup |
| `rememberCoroutineScope()` | Launch coroutines from callbacks (`onClick` → `drawerState.open()`) | Launching during composition |
| `rememberUpdatedState(value)` | A long-lived effect must call the latest lambda/value without restarting | Values the effect should restart on |
| `derivedStateOf { }` | Derive a value that changes less often than its inputs (`firstVisibleItemIndex > 0`) | Simple mapping that changes as often as the input |
| `snapshotFlow { }` | Turn Compose state into a Flow inside an effect (debounce, analytics on scroll) | Reading state that could be passed directly |

```kotlin
@Composable
fun SplashTimeout(onTimeout: () -> Unit) {
    val currentOnTimeout by rememberUpdatedState(onTimeout)
    LaunchedEffect(Unit) {          // runs once; still calls the latest lambda
        delay(2_000)
        currentOnTimeout()
    }
}

val listState = rememberLazyListState()
val showScrollToTop by remember { derivedStateOf { listState.firstVisibleItemIndex > 0 } }

LaunchedEffect(listState) {
    snapshotFlow { listState.firstVisibleItemIndex }
        .distinctUntilChanged()
        .collect { index -> onEvent(FeedEvent.Scrolled(index)) }
}
```

Never perform work (network calls, writes, logging) directly in a composable body. Composition can run many times, out of order, or be discarded.

## One-off Events

Current Google guidance: model ViewModel-originated events (show a message, navigate after save) as **state**, and have the UI report back when it has handled them. Channels and `SharedFlow` can drop events during configuration changes or while the UI is not collecting.

```kotlin
data class EditUiState(val isSaved: Boolean = false, val userMessage: String? = null)

@Composable
fun EditRoute(onSaved: () -> Unit, viewModel: EditViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val snackbarHostState = remember { SnackbarHostState() }
    val currentOnSaved by rememberUpdatedState(onSaved)

    LaunchedEffect(uiState.isSaved) { if (uiState.isSaved) currentOnSaved() }
    uiState.userMessage?.let { message ->
        LaunchedEffect(message) {
            snackbarHostState.showSnackbar(message)
            viewModel.userMessageShown()        // clears userMessage in state
        }
    }
    EditScreen(uiState, viewModel::onEvent, snackbarHostState)
}
```

UI-originated events with no business logic (open a drawer, scroll to top) stay in the UI via `rememberCoroutineScope()`.

## Lists

```kotlin
LazyColumn(contentPadding = PaddingValues(vertical = 8.dp)) {
    item(key = "header", contentType = "header") { FeedHeader() }
    items(items = posts, key = { it.id }, contentType = { "post" }) { post ->
        PostRow(post = post, onClick = { onEvent(FeedEvent.Open(post.id)) }, modifier = Modifier.animateItem())
    }
}
```

- Always provide a stable, unique `key` (database ID, not index). It preserves item state and scroll position on reorder and enables `Modifier.animateItem()` (older versions: `animateItemPlacement()`).
- `contentType` lets Compose reuse compositions between items of the same type in mixed lists.
- Do not nest a `LazyColumn` inside `Column(Modifier.verticalScroll(...))`; use one lazy list with several `item`/`items` blocks. For paging, `collectAsLazyPagingItems()` with `itemKey { it.id }`.

## Previews

```kotlin
@PreviewLightDark
@PreviewFontScale
@Composable
private fun ProfileScreenPreview(@PreviewParameter(ProfileStateProvider::class) state: ProfileUiState) {
    AppTheme { ProfileScreen(uiState = state, onEvent = {}, onBack = {}) }
}

class ProfileStateProvider : PreviewParameterProvider<ProfileUiState> {
    override val values = sequenceOf(ProfileUiState.Loading, ProfileUiState.Error("Offline"), ProfileUiState.Content(fakeProfile))
}
```

- Preview the stateless `XxxScreen` (never the `Route`: no ViewModel or Hilt in previews), wrapped in the app theme, as a `private` function.
- Cover loading, empty, error, and content states, dark theme, large font scale, and a wide device (`@PreviewScreenSizes`). Multipreview annotations such as `@PreviewLightDark` need a recent `ui-tooling-preview`; otherwise stack `@Preview(uiMode = ...)`.

## Type-safe Navigation

Navigation Compose 2.8+ supports `@Serializable` routes (requires the Kotlin serialization plugin):

```kotlin
@Serializable data object Home
@Serializable data class Profile(val userId: String)

NavHost(navController = navController, startDestination = Home) {
    composable<Home> { HomeRoute(onOpenProfile = { id -> navController.navigate(Profile(id)) }) }
    composable<Profile> { ProfileRoute(onBack = navController::popBackStack) }
}

// In ProfileViewModel (Hilt injects SavedStateHandle):
private val route = savedStateHandle.toRoute<Profile>()
```

- Pass IDs, not objects; the destination loads data by ID. Screens receive navigation as lambdas, never the `NavController`.
- Navigation 3 (`androidx.navigation3`) is a newer library where you own the back stack as a list. Check the current docs before choosing it for a new project; follow the existing project's choice otherwise.

## Checklist

- [ ] Each screen has a `Route` (ViewModel, `collectAsStateWithLifecycle`) and a stateless `Screen`.
- [ ] `modifier: Modifier = Modifier` is the first optional param and is applied once to the root.
- [ ] No side effects in composable bodies; each effect has correct keys.
- [ ] ViewModel events are modeled as state and acknowledged; lazy lists use stable `key` and `contentType`.
- [ ] Previews cover all UI states, dark theme, and large fonts.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| ViewModel passed into child composables | Pass state and lambdas; only the `Route` sees the ViewModel |
| `collectAsState()` on Android | `collectAsStateWithLifecycle()` |
| `LaunchedEffect(Unit)` capturing a lambda that changes | `rememberUpdatedState`, or key the effect on the value |
| `SharedFlow` events lost on config change | Model as state + "event handled" callback |
| `items(list)` without `key` | `key = { it.id }` |
| `Modifier` applied to an inner child or twice | Apply the parameter once on the root |
