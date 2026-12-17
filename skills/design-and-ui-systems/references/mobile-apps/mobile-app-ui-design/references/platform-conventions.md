# Platform Conventions: iOS and Android

Platform guidelines change with each OS release. Check the current Apple Human Interface Guidelines (developer.apple.com/design/human-interface-guidelines) and Material Design 3 (m3.material.io) for details. The table below covers conventions that have been stable across recent releases.

## Component Equivalents

| Need | iOS (UIKit / SwiftUI) | Android (Material 3) |
| :--- | :--- | :--- |
| Top-level sections | Tab bar, 3 to 5 items, labels always shown | Navigation bar, 3 to 5 items; navigation rail on medium and wider windows |
| Screen title and actions | Navigation bar: large title that collapses on scroll, back button on the left | Top app bar: title left-aligned (small/medium/large variants), up arrow on the left, actions on the right |
| Main create action | Toolbar or navigation bar button, or a prominent button in content | Floating action button (or extended FAB) bottom-right |
| Back | Back button plus left-edge swipe | System back (gesture or button) with predictive back animation; up arrow for in-app hierarchy |
| Subtask | Sheet with detents (medium, large); grabber visible | Modal bottom sheet; full-screen dialog for complex tasks |
| Short choice list | Action sheet / menu (`Menu`, context menu) | Menu, or modal bottom sheet with list |
| Confirmation of destructive action | Alert with destructive-styled button | Dialog with clear verbs ("Delete", "Cancel") |
| Transient message | Inline banner or HUD; no system toast | Snackbar, optionally with one action (for example Undo) |
| Switch | Toggle (switch) | Switch |
| Segmented views | Segmented control | Segmented button or tabs |
| Search | Search field in navigation bar or a search tab | Search bar / search view in top app bar |
| Pull to refresh | Refresh control | Pull-to-refresh indicator |
| Date/time | Date picker (inline, compact, or wheels) | Date and time picker dialogs or docked picker |
| Long-press options | Context menu with preview | Long press selects or opens a menu |

## Measurements

| Item | iOS | Android |
| :--- | :--- | :--- |
| Minimum touch target | 44 x 44 pt | 48 x 48 dp |
| Default body text | 17 pt (Body text style) | 16 sp (Body Large) |
| Text scaling | Dynamic Type text styles, including accessibility sizes | `sp` units with system font scale (up to 200%, non-linear on Android 14 and later) |
| Units | Points (pt); 1 pt = 2 or 3 px on current iPhones | Density-independent pixels (dp); `sp` for text |
| Common phone canvas for design | 390 x 844 pt or 393 x 852 pt | 412 x 915 dp or 360 x 800 dp |
| Window size breakpoints | Size classes: compact / regular width | Window size classes: compact < 600 dp, medium 600 to 839 dp, expanded 840 dp and above (large and extra-large above that) |
| System font | SF Pro (SF Pro Text / Display chosen automatically) | Roboto or the device font; Roboto Flex available |

## System Areas and Behaviors

| Topic | iOS | Android |
| :--- | :--- | :--- |
| Insets | Safe area: status bar, Dynamic Island or notch, home indicator | Window insets: status bar, display cutout, navigation bar or gesture area, IME (keyboard) |
| Edge-to-edge | Default; content scrolls under translucent bars | Required for apps targeting Android 15 (API 35) and later; handle insets explicitly |
| Back gesture | Left-edge swipe pops the navigation stack | Edge swipe from either side triggers system back; predictive back previews the destination |
| Dark appearance | Light/Dark appearance, semantic system colors | Light/dark theme, dynamic color from wallpaper (Android 12+) |
| Reduced motion | Reduce Motion setting | Remove animations setting |
| Screen reader | VoiceOver | TalkBack |
| Haptics | UIFeedbackGenerator / SwiftUI `sensoryFeedback` | `HapticFeedbackConstants` / Compose `LocalHapticFeedback` |
| Permissions | One system prompt per permission; denial is sticky, changed in Settings | Runtime permissions; after repeated denial the system stops showing the prompt |
| Notifications permission | Requested at runtime | Runtime permission since Android 13 (`POST_NOTIFICATIONS`) |

## Shared Versus Per-Platform Decisions

Keep shared across platforms:
- Information architecture, flows, copy, iconography meaning, brand colors and type for headlines, illustration style.

Adapt per platform:
- Navigation chrome (title alignment, back affordance, FAB versus toolbar action).
- Transient feedback (snackbar versus inline banner).
- Pickers, menus, sheets, and alerts: use the native component.
- System font for body text.

Cross-platform frameworks (Flutter, React Native, Compose Multiplatform) make a single look easy. Use their platform-adaptive components where they exist, and check the items above on both platforms before release.
