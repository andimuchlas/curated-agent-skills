---
name: adaptive-and-accessible-ux
description: Adaptive and accessible Android UX in Jetpack Compose, covering window size classes, list-detail and supporting-pane layouts, NavigationSuiteScaffold, foldable postures, edge-to-edge and WindowInsets (including IME), predictive back, accessibility semantics and TalkBack, touch targets and font scaling, loading/empty/error/content states, permission request UX, and haptics. Use when making an Android app work on tablets, foldables, or large screens, fixing content under the status bar or keyboard, adding predictive back, auditing accessibility or TalkBack, designing loading/error states, or requesting runtime permissions.
---

# Adaptive and Accessible UX

## Contents
- Overview
- When to Use
- Window Size Classes and Adaptive Layouts
- Edge-to-Edge and Insets
- Predictive Back
- Accessibility
- UX States
- Permissions UX
- Haptics and Feedback
- Checklist
- Pitfalls

## Overview

An Android app runs on phones, tablets, foldables, desktops-in-windows, and with TalkBack, 200% fonts, and gesture navigation. Design for window size, not device type, draw edge-to-edge with correct insets, and make every state and control perceivable. Most of this is cheap when built in from the start and expensive to retrofit.

## When to Use

- New screens that must work on phones and large screens.
- Content hidden behind system bars, display cutouts, or the keyboard.
- Accessibility audit, TalkBack bug reports, Play Console pre-launch accessibility warnings.
- Designing loading, empty, error states, or permission flows.

Not for: theme and color roles (`material3-design-system`), composable structure (`compose-ui-patterns`).

## Window Size Classes and Adaptive Layouts

Width breakpoints: **compact** < 600dp (most phones portrait), **medium** 600–840dp (foldables unfolded, small tablets portrait), **expanded** ≥ 840dp (tablets landscape, desktop windows). Newer versions of `androidx.window` add large (≥ 1200dp) and extra-large (≥ 1600dp).

```kotlin
val windowSizeClass = currentWindowAdaptiveInfo().windowSizeClass
val isExpanded = windowSizeClass.isWidthAtLeastBreakpoint(WindowSizeClass.WIDTH_DP_EXPANDED_LOWER_BOUND)
```

`currentWindowAdaptiveInfo()` comes from `material3-adaptive` (`libs.androidx.compose.material3.adaptive`). The `isWidthAtLeastBreakpoint` API is from recent `androidx.window`; older versions use `windowSizeClass.windowWidthSizeClass == WindowWidthSizeClass.EXPANDED`. The adaptive libraries change quickly, so check the current docs for your version.

Workflow:
1. Decide per screen what changes at medium/expanded: navigation component, number of panes, max content width.
2. Base decisions on **window** size (multi-window and desktop windowing make device checks wrong). Never lock orientation; Android 16 ignores orientation and resizability restrictions on large screens for apps targeting API 36.
3. Constrain reading width on large screens: `Modifier.widthIn(max = 640.dp)` for forms and text.

**Navigation that adapts automatically** (`material3-adaptive-navigation-suite`):

```kotlin
NavigationSuiteScaffold(
    navigationSuiteItems = {
        TopLevelDestination.entries.forEach { dest ->
            item(
                selected = dest == currentDestination,
                onClick = { onNavigate(dest) },
                icon = { Icon(dest.icon, contentDescription = null) }, // label already describes it
                label = { Text(stringResource(dest.labelRes)) },
            )
        }
    },
) { AppNavHost() }
```

It shows a navigation bar on compact, a rail on medium/expanded, and can be customized per window size.

**Canonical layouts** (`material3-adaptive-layout`, `-navigation`): `ListDetailPaneScaffold` (inbox, settings), `SupportingPaneScaffold` (main content + related info), and feed (lazy grid with adaptive columns). Sketch, based on the 1.1-era API:

```kotlin
val navigator = rememberListDetailPaneScaffoldNavigator<Long>()
val scope = rememberCoroutineScope()

NavigableListDetailPaneScaffold(
    navigator = navigator,
    listPane = {
        AnimatedPane {
            MailList(onOpen = { id -> scope.launch { navigator.navigateTo(ListDetailPaneScaffoldRole.Detail, id) } })
        }
    },
    detailPane = {
        AnimatedPane {
            navigator.currentDestination?.contentKey?.let { id -> MailDetail(id) } ?: EmptyDetailPlaceholder()
        }
    },
)
```

One pane on compact (detail replaces list, back returns), two panes side by side on expanded. `navigateTo` became `suspend` and `content` was renamed `contentKey` between versions. Verify against your library version.

**Foldables** (conceptual): `currentWindowAdaptiveInfo().windowPosture` exposes `isTabletop` and hinge bounds. In tabletop posture (half-folded, horizontal hinge), put content above the hinge and controls below (video players, camera). Avoid placing interactive elements across a separating hinge. Test with the resizable and foldable emulators.

## Edge-to-Edge and Insets

Apps targeting Android 15 (API 35) are edge-to-edge by default; call `enableEdgeToEdge()` for consistent behavior on older versions.

```kotlin
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { AppTheme { AppRoot() } }
    }
}
```

- `Scaffold` passes `innerPadding` that accounts for its bars and system insets. Apply it to the content, and for lists use it as `contentPadding` so items scroll behind the bars but the last item is reachable:

```kotlin
Scaffold(topBar = { TopAppBar(title = { Text("Inbox") }) }) { innerPadding ->
    LazyColumn(contentPadding = innerPadding) { /* items */ }
}
```

- Without `Scaffold`: `Modifier.windowInsetsPadding(WindowInsets.safeDrawing)` (system bars + cutout + IME), or `WindowInsets.systemBars` / `displayCutout` individually.
- Keyboard: set `android:windowSoftInputMode="adjustResize"` on the activity and use `Modifier.imePadding()` on the container holding text fields and the bottom action button. Do not apply IME padding twice (Scaffold content + child).
- Backgrounds draw behind bars; tappable content and text stay inside safe insets. Use `Modifier.consumeWindowInsets(...)` when a parent already applied padding.
- Do not set status/navigation bar colors (deprecated and ignored on Android 15+). Contrast of bar icons is handled by `enableEdgeToEdge()` based on theme.

## Predictive Back

Predictive back previews the destination while the user swipes. Opt in on the application in the manifest:

```xml
<application android:enableOnBackInvokedCallback="true" ... >
```

Apps targeting Android 16 (API 36) get it by default. Navigation Compose and Material components (sheets, drawers, search) support it in recent versions.

```kotlin
BackHandler(enabled = isEditing) { onEvent(EditEvent.DiscardRequested) }

PredictiveBackHandler(enabled = sheetVisible) { progress: Flow<BackEventCompat> ->
    try {
        progress.collect { event -> sheetScale = 1f - event.progress * 0.1f } // animate with the gesture
        onDismiss()                                                          // gesture committed
    } catch (e: CancellationException) {
        sheetScale = 1f                                                      // gesture cancelled
        throw e
    }
}
```

`BackHandler` only intercepts the final back event; `PredictiveBackHandler` (activity-compose 1.8+) also receives progress. Only intercept back when the screen has real state to handle (unsaved edits, open panel); otherwise let navigation handle it. Back-handling APIs are evolving (a newer `navigationevent` library exists), so check current docs.

## Accessibility

1. **Content descriptions.** Meaningful icons and images get a short `contentDescription` describing purpose ("Delete", not "trash can icon"). Decorative images and icons next to a visible label get `contentDescription = null`. Localize all descriptions.
2. **Grouping.** Make a row read as one item: `Modifier.semantics(mergeDescendants = true) {}`, or `Modifier.clickable` on the row (clickable merges children). Use `clearAndSetSemantics { contentDescription = "..." }` when the merged text reads badly.
3. **Roles and state.** Custom controls declare `role = Role.Switch`/`Role.Button` and `stateDescription`; prefer `Modifier.toggleable`/`selectable` which set these. Mark section titles with `semantics { heading() }` so TalkBack users can jump between them.
4. **Custom actions** for swipe-only gestures (swipe to delete): `semantics { customActions = listOf(CustomAccessibilityAction("Delete") { onDelete(); true }) }`.
5. **Touch targets** at least 48x48dp. Material components enforce this; for custom clickables use `Modifier.minimumInteractiveComponentSize()` or explicit `sizeIn(minWidth = 48.dp, minHeight = 48.dp)`.
6. **Font scale up to 200%** (nonlinear scaling on Android 14+). Use `sp` for text, avoid fixed heights on text containers (`heightIn(min = ...)` instead), allow wrapping, and test with `@PreviewFontScale`.
7. **Contrast**: 4.5:1 for body text, 3:1 for large text and essential UI component boundaries. Theme color roles pair correctly; custom colors need checking. Never convey state by color alone.
8. **Test**: navigate each new screen with TalkBack (swipe through, double-tap actions, headings navigation), run the Accessibility Scanner app, and in Compose UI tests assert semantics (`onNodeWithContentDescription`, `assertHasClickAction`). Recent `ui-test` versions offer `enableAccessibilityChecks()`.

## UX States

Model every screen's state explicitly so no state is forgotten:

```kotlin
sealed interface OrdersUiState {
    data object Loading : OrdersUiState
    data object Empty : OrdersUiState
    data class Error(val message: String, val canRetry: Boolean) : OrdersUiState
    data class Content(val orders: ImmutableList<OrderUi>, val isRefreshing: Boolean) : OrdersUiState
}
```

- **Loading**: skeleton placeholders for content with known layout (lists, cards); a centered `CircularProgressIndicator` only for short, layout-unknown waits. Do not show a spinner for under ~300ms waits; avoid flicker.
- **Refreshing** keeps existing content visible (pull-to-refresh, `isRefreshing`), never replaces it with a full-screen spinner.
- **Empty**: explain why and offer the next action ("No orders yet" + "Browse products").
- **Error**: plain language, what the user can do, and a Retry button. Transient errors on content screens go in a Snackbar while keeping stale content.
- Announce important async results to TalkBack: `semantics { liveRegion = LiveRegionMode.Polite }` on the status text.

## Permissions UX

1. Request **in context**, when the user triggers the feature (tap "Scan" → camera), never all at app start.
2. Before the system dialog, explain the benefit if it is not obvious from context.
3. Handle denial gracefully: the feature degrades, the app keeps working.
4. After a denial, `shouldShowRequestPermissionRationale` returning `false` usually means "don't ask again"; the system dialog will not appear. Show an explanation with a button to app settings.

```kotlin
val activity = LocalActivity.current // activity-compose 1.10+; older: unwrap LocalContext
val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
    when {
        granted -> onEvent(ScanEvent.PermissionGranted)
        activity != null && !ActivityCompat.shouldShowRequestPermissionRationale(activity, Manifest.permission.CAMERA) ->
            onEvent(ScanEvent.PermissionPermanentlyDenied) // UI shows "Open settings"
        else -> onEvent(ScanEvent.PermissionDenied)
    }
}

fun Context.openAppSettings() = startActivity(
    Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", packageName, null))
)
```

Prefer permission-free APIs where they exist: the Photo Picker instead of storage permissions, `ACCESS_COARSE_LOCATION` when precise is not needed.

## Haptics and Feedback

- Every tap gives visible feedback (ripple from `clickable`/Material components; do not disable it with `indication = null` on interactive elements).
- Use haptics sparingly for meaningful moments: long-press, toggles, confirming a destructive action. `LocalHapticFeedback.current.performHapticFeedback(HapticFeedbackType.LongPress)`. Newer Compose versions add types such as `Confirm`, `Reject`, `ToggleOn`; check your version.
- Respect system settings: platform haptic constants honor the user's touch feedback setting; custom vibration patterns may not.
- Pair async actions with progress or a Snackbar so the user knows the action was received.

## Checklist

- [ ] Layout decisions use window size classes; verified at compact, medium, expanded, and in multi-window.
- [ ] Edge-to-edge on; no content under bars or cutouts; IME does not cover inputs or the submit button.
- [ ] Predictive back opted in; custom back handling only where needed.
- [ ] TalkBack pass done; icons described or nulled correctly; headings marked; targets >= 48dp.
- [ ] 200% font scale preview shows no clipped text.
- [ ] Loading, empty, error, content states all designed; errors offer retry.
- [ ] Permissions requested in context, denial and "don't ask again" handled.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| `if (isTablet)` based on device | Window size classes |
| Locked portrait orientation | Support resizing; adapt the layout |
| Ignoring `innerPadding` from `Scaffold` | Apply as padding or list `contentPadding` |
| Text field hidden by keyboard | `adjustResize` + `imePadding()` |
| Icons with `contentDescription = "icon"` or missing for icon-only buttons | Describe the action; `null` only for decorative |
| Fixed `height(48.dp)` on text rows | `heightIn(min = 48.dp)` |
| Full-screen spinner on every refresh | Keep content, show refresh indicator |
| Requesting all permissions at launch | Request in context with rationale |
