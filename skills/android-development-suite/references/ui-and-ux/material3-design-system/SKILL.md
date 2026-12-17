---
name: material3-design-system
description: Material 3 theming and component guidance for Jetpack Compose, covering MaterialTheme setup, color roles (primary, surface, surfaceContainer, on-colors), dynamic color with fallback, seed-based schemes from Material Theme Builder, typography and shape scales, custom tokens via CompositionLocal, dark theme, choosing buttons/app bars/navigation components, and visual restraint. Use when setting up or reviewing a Material 3 theme, Material You / dynamic color, dark mode, design tokens or spacing in Compose, picking the right M3 component, or when an Android UI looks inconsistent or uses hard-coded colors.
---

# Material 3 Design System

## Contents
- Overview
- When to Use
- Theme Setup
- Color Roles
- Typography and Shapes
- Custom Tokens with CompositionLocal
- Component Selection
- Restraint
- Checklist
- Pitfalls

## Overview

A Material 3 app has one theme composable that provides a `ColorScheme`, `Typography`, and `Shapes`, plus any app-specific tokens. Every component reads from it. If a screen contains `Color(0xFF...)` or a raw `fontSize = 18.sp`, the design system is being bypassed and dark theme, dynamic color, and accessibility will break in that spot.

## When to Use

- Creating the theme for a new app or migrating from Material 2 / XML themes.
- Reviewing UI for hard-coded colors, inconsistent type, or wrong component choice.
- Adding brand colors, dark theme, dynamic color, or spacing tokens.

Not for: layout across screen sizes and accessibility (`adaptive-and-accessible-ux`), general visual taste and anti-slop review (`design-and-ui-systems`).

## Theme Setup

1. Pick one seed (brand) color. Generate light and dark schemes with **Material Theme Builder** (web tool or Figma plugin). Export as Compose Kotlin; it produces `Color.kt` and `Theme.kt` with full `lightColorScheme(...)`/`darkColorScheme(...)` definitions.
2. Choose a typeface pair at most (one is usually enough). Map it into the type scale.
3. Write the theme composable:

```kotlin
@Composable
fun AppTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    dynamicColor: Boolean = true,
    content: @Composable () -> Unit,
) {
    val colorScheme = when {
        dynamicColor && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
            val context = LocalContext.current
            if (darkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
        darkTheme -> DarkColors     // generated from the seed
        else -> LightColors
    }
    CompositionLocalProvider(LocalSpacing provides Spacing()) {
        MaterialTheme(colorScheme = colorScheme, typography = AppTypography, shapes = AppShapes, content = content)
    }
}
```

- **Dynamic color** (Android 12+, API 31) derives the scheme from the user's wallpaper. The fallback scheme is used below API 31 and when you disable it.
- Brand-heavy apps may turn dynamic color off, or keep it and reserve the brand color for the logo and key moments. Decide once, app-wide.
- With edge-to-edge (default when targeting Android 15+), do not set status/navigation bar colors in the theme; content draws behind the bars. See `adaptive-and-accessible-ux`.
- Material 3 Expressive (`MaterialExpressiveTheme`, new motion and shape options) is experimental at the time of writing. Check the current material3 release notes before adopting it.

## Color Roles

Components must use **roles**, never literal colors. Roles adapt to light/dark and dynamic color; literals do not.

| Role | Use for |
| :--- | :--- |
| `primary` / `onPrimary` | Highest-emphasis actions: filled button, FAB, active states |
| `primaryContainer` / `onPrimaryContainer` | Less prominent emphasized areas: selected chip, tonal FAB, highlighted card |
| `secondary`, `tertiary` (+ containers) | Supporting accents; tertiary for contrasting highlights. Use sparingly |
| `surface` / `onSurface` | Default background and text |
| `onSurfaceVariant` | Secondary text, icons, captions |
| `surfaceContainerLowest` … `surfaceContainerHighest` | Layered surfaces: cards, sheets, navigation bar, dialogs. Higher = more prominent container |
| `outline` / `outlineVariant` | Borders of text fields and outlined buttons / dividers and subtle borders |
| `error` / `onError` / `errorContainer` | Errors only, not "red for decoration" |
| `inverseSurface` / `inverseOnSurface` | Snackbars and other inverted elements |

Rules:
- Every background role has a matching `on*` role for content on top of it. Pair them: `primaryContainer` background with `onPrimaryContainer` text. Mixing pairs breaks contrast.
- `Surface(color = ...)` sets `LocalContentColor` automatically via `contentColorFor`; children using default `Text`/`Icon` colors then follow.
- In M3, elevation is expressed mostly with surface container roles (and tonal elevation), not shadows.

```kotlin
Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
    Text("Balance", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
}
```

Semantic colors the scheme lacks (success, warning) go in a custom token class (below), defined for light and dark, with on-colors and checked contrast.

## Typography and Shapes

The type scale has 15 styles: `display`, `headline`, `title`, `body`, `label`, each in `Large`/`Medium`/`Small`.

```kotlin
val AppTypography = Typography().run {
    copy(
        titleLarge = titleLarge.copy(fontFamily = Brand),
        bodyLarge = bodyLarge.copy(fontFamily = Brand),
    )
}
```

- Use `MaterialTheme.typography.bodyLarge` etc. Do not set `fontSize` inline. If a needed style is missing, the design is probably using too many sizes.
- Typical mapping: screen title `titleLarge` (top app bar), section header `titleMedium`, body `bodyLarge`/`bodyMedium`, buttons and chips `labelLarge`, captions `bodySmall`. `display*` is for large hero numbers, rarely used.
- Shapes scale: `extraSmall`, `small`, `medium`, `large`, `extraLarge`. Components already map to these (cards `medium`, dialogs `extraLarge`). Override the scale, not individual components, to change the app's corner style.

## Custom Tokens with CompositionLocal

```kotlin
@Immutable
data class Spacing(val xs: Dp = 4.dp, val sm: Dp = 8.dp, val md: Dp = 16.dp, val lg: Dp = 24.dp, val xl: Dp = 32.dp)

val LocalSpacing = staticCompositionLocalOf { Spacing() }

val MaterialTheme.spacing: Spacing
    @Composable @ReadOnlyComposable get() = LocalSpacing.current

// usage
Column(Modifier.padding(MaterialTheme.spacing.md), verticalArrangement = Arrangement.spacedBy(MaterialTheme.spacing.sm)) { }
```

- `staticCompositionLocalOf` for values that rarely change (spacing, extended colors); `compositionLocalOf` if it changes at runtime and only readers should recompose.
- Use the same pattern for `ExtendedColors(success, onSuccess, warning, onWarning)` with light/dark instances chosen in `AppTheme`.
- Do not put data, ViewModels, or callbacks in CompositionLocals. They are for theme-like, tree-scoped values.

## Component Selection

**Buttons by emphasis** (highest to lowest):

| Component | Use |
| :--- | :--- |
| `FloatingActionButton` / `ExtendedFloatingActionButton` | The single primary action of a screen (compose, add) |
| `Button` (filled) | Primary action in a flow: Save, Continue, Pay |
| `FilledTonalButton` | Important but secondary: "Add to cart" next to a primary |
| `ElevatedButton` | Needs separation from a patterned background; rare |
| `OutlinedButton` | Secondary alternative next to a filled button (Cancel / Back) |
| `TextButton` | Lowest emphasis: dialog actions, "Learn more", "Skip" |

**Top app bars:** `TopAppBar` (default), `CenterAlignedTopAppBar` (single top-level screen, brand feel), `MediumTopAppBar` / `LargeTopAppBar` (title-heavy screens that collapse on scroll with `TopAppBarDefaults.exitUntilCollapsedScrollBehavior()` + `Modifier.nestedScroll(scrollBehavior.nestedScrollConnection)`). Some of these APIs require `@OptIn(ExperimentalMaterial3Api::class)` depending on version.

**Navigation:**

| Destinations / width | Component |
| :--- | :--- |
| 3–5 top-level, compact width | `NavigationBar` |
| 3–7 top-level, medium/expanded width | `NavigationRail` |
| Many destinations or expanded width with labels | `ModalNavigationDrawer` / `PermanentNavigationDrawer` |
| Must adapt automatically | `NavigationSuiteScaffold` (see `adaptive-and-accessible-ux`) |

Other: `ModalBottomSheet` for contextual actions, `AlertDialog` only for decisions that block progress, `Snackbar` for brief feedback with optional undo, `FilterChip` for filters, `SegmentedButton` for 2–5 mutually exclusive options.

## Restraint

Material 3 gives you many tools; a sober app uses few of them.

- **One primary action per screen.** One filled button or FAB. Everything else is tonal, outlined, or text.
- **No random colors or gradients.** Every color comes from a role or a documented token. Gradients only if the brand system defines them, and never behind text.
- **Accent colors carry meaning.** `primary` means "interactive/selected", `error` means error. Using them as decoration dilutes that.
- **Few type styles per screen** (3–4). Hierarchy comes from size and weight, not from color variety.
- **Consistent spacing** from the spacing scale (4/8/16/24/32). No `13.dp`.
- **Standard components first.** A custom component is justified only when no M3 component fits; it still uses theme roles.
- **Icons from one set** (Material Symbols), one style (outlined or rounded), consistent size (24dp standard).

## Checklist

- [ ] Single `AppTheme` wraps the app; previews use it too.
- [ ] Light and dark schemes generated from one seed; dynamic color decision documented.
- [ ] No `Color(0x...)`, `Color.Red`, or inline `fontSize` in feature code (`grep` for them).
- [ ] Background/on-color pairs match; custom semantic colors have on-colors for both themes.
- [ ] Button emphasis matches action importance; one primary action per screen.
- [ ] Navigation component matches destination count and window width.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Hard-coded colors in components | Color roles or extended tokens |
| Text color set to `Color.Black` / `Color.White` | `onSurface` / `onPrimary` etc., or rely on `LocalContentColor` |
| Using `primary` as a large background everywhere | `primaryContainer` or surface roles; keep `primary` for actions |
| Dark theme as an afterthought | Generate both schemes up front; preview with `@PreviewLightDark` |
| Several filled buttons competing on one screen | One filled, the rest tonal/outlined/text |
| Custom `Theme.kt` copied without `surfaceContainer*` roles | Regenerate with Material Theme Builder |
| Spacing values chosen ad hoc | Spacing token via `CompositionLocal` |
