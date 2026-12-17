---
name: mobile-app-ui-design
description: Platform-aware mobile app UI/UX design for iOS and Android phones and tablets, covering user flows, information architecture, navigation patterns (tab bar, stack, navigation bar/rail, sheets), touch targets and thumb reach, safe areas, mobile typography with Dynamic Type and font scaling, forms and keyboards, loading/empty/error/offline states, onboarding and permission priming, gestures with visible alternatives, dark mode, motion, accessibility, and review checklists, plus clickable HTML prototypes at device sizes. Use when designing or reviewing a mobile app screen, flow, onboarding, navigation, mockup, or wireframe, or when a mobile UI feels cluttered, hard to tap, or off-platform. For Compose implementation use android-development-suite; for Flutter code use flutter-dart-toolkit.
---

# Mobile App UI Design

## Contents
- Overview
- When to Use
- Workflow
- Layout, Reach, and Safe Areas
- Navigation
- Typography and Color
- Forms and Input
- States
- Onboarding and Permissions
- Gestures, Motion, and Feedback
- Accessibility
- Prototyping Deliverables
- Review Checklist
- Pitfalls

## Overview

A phone screen is small, held in one hand, used in bad light, interrupted often, and read at a glance. Good mobile UI follows from those constraints: one primary task per screen, controls where the thumb reaches, text that scales, and states for every failure. Platform conventions are part of usability: an iOS user expects a back swipe from the left edge and a tab bar; an Android user expects system back and predictive back animation. Design one product with two native dialects, not one generic look on both.

Platform details (sizes, components, system behaviors) are in `references/platform-conventions.md`.

## When to Use

- Designing a new app, screen, or flow (sign-up, checkout, booking, settings).
- Reviewing an existing mobile design or screenshot for usability problems.
- Choosing a navigation model or deciding what goes in the tab bar.
- Producing wireframes, a mockup, or a clickable prototype before implementation.

Not for: implementation details in Compose (`android-development-suite`) or Flutter (`flutter-dart-toolkit`), or web landing pages (`landing-page`).

## Workflow

1. **Jobs and frequency.** List the 3 to 5 things users do most, with rough frequency. Frequency decides placement: daily actions get a tab or the primary button; rare actions go in settings or an overflow menu.
2. **Flow before screens.** Write each job as steps (`Home > Product > Cart > Pay > Done`). Count taps and decisions. Remove steps before styling them.
3. **Information architecture.** Group destinations into at most 5 top-level sections. If there are more, the grouping is wrong, not the tab bar.
4. **Wireframes in grayscale.** Hierarchy, spacing, and copy first. Color added before structure hides structural problems.
5. **Platform pass.** Map each component to its iOS and Android equivalent (see the reference table). Decide what differs per platform and what stays shared.
6. **States pass.** For every screen, design loading, empty, error, offline, and partial-data states (see States).
7. **Accessibility pass.** Largest text size, screen reader order, contrast, target sizes.
8. **Prototype and test.** Five users doing the top jobs on a real phone find most severe problems. Watch where they hesitate; do not ask whether they like it.

## Layout, Reach, and Safe Areas

- **Thumb reach.** Primary actions belong in the lower half or bottom bar. Top corners are the hardest area to reach one-handed; keep destructive or rare actions there, not the main action.
- **Touch targets.** Minimum 44 x 44 pt (iOS) and 48 x 48 dp (Android), including invisible padding. Keep at least 8 pt/dp between adjacent targets. An icon can be 24 pt visually inside a 44 pt target.
- **Safe areas.** Never place interactive controls under the status bar, notch or Dynamic Island, camera cutout, or home indicator / gesture bar. Backgrounds extend edge to edge; content and controls respect the insets.
- **Spacing scale.** Use one 4- or 8-point scale (4, 8, 12, 16, 24, 32). Screen side margins are usually 16 to 20 pt/dp on phones; widen them or cap content width on tablets.
- **One primary action per screen.** One filled button. Secondary actions are tonal, outlined, or text buttons. Two filled buttons side by side force the user to read both.
- **Lists over cards.** Plain lists with dividers or spacing scan faster than stacks of shadowed cards. Use cards when items are heterogeneous or need their own actions.
- **Tablets and foldables.** Do not stretch a phone layout. Use list-detail (two panes), a navigation rail or sidebar, and a readable content width (about 600 to 840 dp for text).

## Navigation

| Pattern | Use when | Avoid when |
| :--- | :--- | :--- |
| Tab bar (iOS) / navigation bar (Android) | 3 to 5 peer top-level sections used often | Fewer than 3 sections, or sections used once a month |
| Stack push | Drilling from a list into detail | Switching between peer sections |
| Modal sheet / bottom sheet | A self-contained subtask (compose, filter, pick) the user finishes or cancels | Long multi-step flows or content the user needs to keep open |
| Navigation rail / sidebar | Tablets, foldables, landscape, desktop-class windows | Compact phone width |
| Navigation drawer (hamburger) | Many infrequent destinations on Android or web-like apps | Hiding the main sections; usage drops when they leave the screen |
| Segmented control / tabs within a screen | 2 to 4 views of the same data | Unrelated destinations |

Rules:
- Tab labels are short nouns ("Home", "Orders", "Profile"). Always show text labels with icons; icon-only tabs are guessed wrong.
- Each tab keeps its own navigation stack. Tapping the active tab scrolls to top or pops to root.
- Back must always work and never lose user input silently. Confirm discarding a non-empty form.
- Deep links land on the right screen with a working back path.
- Do not put the main create action in a corner overflow menu. Use a primary button, a floating action button (Android), or a toolbar button (iOS).

## Typography and Color

- **Scale with the system.** Use Dynamic Type text styles on iOS and `sp` with the Material type scale on Android. Test at the largest accessibility size and at 200% font scale: text wraps, rows grow, nothing truncates mid-word or overlaps.
- **Body size.** iOS default body is 17 pt; Material body large is 16 sp. Do not set body text below about 15 pt/sp. Captions at 12 to 13 pt/sp are for metadata only.
- **Hierarchy with few levels.** Title, section header, body, caption. Distinguish with size and weight, not with five colors.
- **System fonts by default.** SF Pro on iOS and Roboto or the device font on Android read well and support every script. A brand font for headlines is fine; keep body text legible.
- **Color roles, not hex values.** Define roles (primary, on-primary, surface, on-surface, outline, error) and a dark variant for each. One accent color for interactive elements.
- **Contrast.** At least 4.5:1 for body text and 3:1 for large text and essential icons or control boundaries (WCAG 2.2). Check both light and dark themes.
- **Dark mode is a second design.** Use dark gray surfaces rather than pure black for large areas, lower elevation shadows, and desaturated accents. Never invert images or brand marks automatically.
- **Do not rely on color alone** for status, errors, or selection. Add an icon, label, or shape.

## Forms and Input

- Ask only for what is needed now. Every field removed raises completion more than any styling.
- Label above the field and keep it visible while typing. Placeholder text is a hint, not a label.
- Pick the keyboard type for each field (email, number, phone, URL) and the content type for autofill (name, email, one-time code, new password, address).
- Allow paste into every field, including OTP and password fields. Support password managers and passkeys.
- Validate on leaving a field or on submit, not on every keystroke. Put the error message under the field, say what to do ("Use at least 8 characters"), and keep the user's input.
- Keep the submit button visible above the keyboard or scroll the focused field into view.
- Use pickers for bounded choices (date, country) and free text for unbounded ones. Long pickers need search.

## States

Design every screen in these states before calling it done:

| State | What to show |
| :--- | :--- |
| Loading (first time) | Skeleton matching the final layout, or a spinner only if under about a second |
| Loading (refresh) | Keep existing content; show pull-to-refresh or a small progress indicator |
| Empty | Why it is empty and the next action ("No orders yet" + "Browse products") |
| Error | Plain-language cause, what the user can do, a retry action; keep any data already loaded |
| Offline | Cached content marked as possibly stale, queued actions shown as pending |
| Partial | Some items failed; show the rest and mark the failures |
| Success | Brief confirmation (toast/snackbar or inline), then move on; avoid modal "Success!" dialogs |

Optimistic updates (show the change immediately, roll back on failure) make likes, toggles, and reorders feel instant. Do not use them for payments or irreversible actions.

## Onboarding and Permissions

- Let users reach value before sign-up where the product allows it. Ask for an account when it is needed (saving, syncing, purchasing).
- Skip feature-tour carousels. If a feature needs explaining, explain it in context the first time it appears.
- Request permissions at the moment of use, after a short in-app explanation of the benefit ("Allow location to show stores near you"). Asking for everything on first launch gets denials that are hard to reverse.
- Design the denied path: the feature still degrades usefully, with a way to open system settings.
- Notifications: ask after the user has done something that makes notifications useful (placed an order, followed a topic).

## Gestures, Motion, and Feedback

- Every gesture needs a visible alternative. Swipe-to-delete also needs an edit mode or a menu item; pinch-to-zoom also needs buttons where zoom matters.
- Do not override system gestures: left-edge back swipe (iOS), back gesture from either edge (Android), home swipe from the bottom.
- Respond to every tap within about 100 ms (pressed state, ripple, or highlight). If the action takes longer, show progress.
- Motion explains spatial relationships (a sheet rises from below, detail expands from its list row). Keep most transitions in the 150 to 350 ms range, and respect Reduce Motion / Remove animations settings.
- Haptics confirm meaningful events (success, error, toggle, reaching a detent). Do not add haptics to every tap.
- Undo beats confirmation dialogs for reversible destructive actions ("Message deleted. Undo").

## Accessibility

- Every icon-only control has an accessible label that names the action ("Delete message", not "Trash icon").
- Screen reader order follows visual order; group related text (a list row reads as one item).
- Targets meet the minimum sizes above; no gestures that require precise timing or multiple fingers without an alternative.
- Layouts survive the largest text size; horizontal scrolling of text is a failure.
- Captions for video, text alternatives for meaningful images, no information conveyed only by sound or color.
- Test with VoiceOver and TalkBack at least once per major flow.

## Prototyping Deliverables

When asked to design screens without a design tool, produce a self-contained HTML prototype:

- One frame per screen at a real device size (for example 390 x 844 pt for a current iPhone, 412 x 915 dp for a common Android phone), laid out side by side or with tap-through navigation.
- Status bar, safe areas, and home indicator drawn so placement can be judged.
- System font stack (`-apple-system, "SF Pro Text", Roboto, "Segoe UI", sans-serif`), the token roles above as CSS variables, light and dark theme.
- Realistic content: real-length names, prices, long titles, an empty state, and an error state. Lorem ipsum hides layout problems.
- Annotate decisions briefly next to the frame (why this navigation, what the primary action is), not inside the UI.

For production, hand over a component inventory, tokens, spacing scale, and the states table per screen rather than only static pictures.

## Review Checklist

- [ ] Each screen has one primary action, placed within thumb reach.
- [ ] Top-level navigation has 3 to 5 labeled sections, or a justified alternative.
- [ ] All targets are at least 44 pt / 48 dp; no controls in unsafe areas.
- [ ] Text uses system text styles and survives the largest size and 200% scale.
- [ ] Contrast passes in light and dark themes; color is never the only signal.
- [ ] Loading, empty, error, offline, and partial states exist for every data screen.
- [ ] Forms use correct keyboards and autofill, keep input on error, and allow paste.
- [ ] Permissions are requested in context with a working denied path.
- [ ] Every gesture has a visible alternative; system gestures are untouched.
- [ ] Back never loses data silently; deep links have a back path.
- [ ] Platform conventions checked against `references/platform-conventions.md`.
- [ ] Tested with VoiceOver/TalkBack and on a real phone, one-handed.

## Pitfalls

- Copying iOS chrome onto Android (or the reverse): left-chevron back buttons and centered titles on Android, Android-style FAB and snackbars dropped unchanged into iOS.
- Hamburger menus hiding the main sections of a 4-section app.
- Icon-only tab bars and toolbars that users must guess.
- Fixed-height rows and text containers that clip at larger font sizes.
- Splash screens and carousels between the user and the first useful screen.
- Permission prompts on first launch before any context.
- Designing only the happy path with perfect data, then improvising errors during implementation.
- Tiny gray text on gray backgrounds chosen for a "clean" look.
- Modal dialogs for success messages and for every confirmation.
