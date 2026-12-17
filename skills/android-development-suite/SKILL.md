---
name: android-development-suite
description: Native Android engineering suite with Kotlin and Jetpack Compose. Covers UI/UX (Compose patterns, Material 3 theming and design tokens, adaptive layouts for phones/tablets/foldables, edge-to-edge, accessibility, Compose performance) and system design (recommended app architecture with UI/domain/data layers, unidirectional data flow, Hilt dependency injection and scopes, OOP and SOLID in Kotlin, abstraction with interfaces/sealed types, singleton done right, stable/frozen abstractions and immutability, coroutines and Flow, Room/DataStore/Retrofit, testing). Use when building, designing, refactoring, or reviewing an Android app, Compose screen, ViewModel, repository, Hilt module, or Android architecture.
---

# Android Development Suite

Engineering playbook for native Android apps in Kotlin with Jetpack Compose, following Google's official architecture guidance. For Flutter, use `flutter-dart-toolkit`.

Locate the topic and read `references/<category>/<topic>/SKILL.md`.

---

## Catalog & Quick Navigation

### 1. UI & UX (`references/ui-and-ux/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **compose-ui-patterns** | `ui-and-ux/compose-ui-patterns` | State hoisting, stateless composables, slots, modifiers, side effects, lists, previews, navigation in Compose. |
| **material3-design-system** | `ui-and-ux/material3-design-system` | Material 3 theming: color roles, dynamic color, typography and shape scales, custom tokens, dark theme, component usage. |
| **adaptive-and-accessible-ux** | `ui-and-ux/adaptive-and-accessible-ux` | Window size classes, tablets/foldables, edge-to-edge and insets, predictive back, accessibility, UX states, permissions UX. |
| **compose-performance** | `ui-and-ux/compose-performance` | Recomposition, stability, lazy list keys, deferred reads, Baseline Profiles, Macrobenchmark. |

### 2. Architecture & System Design (`references/architecture-and-design/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **app-architecture** | `architecture-and-design/app-architecture` | UI/domain/data layers, ViewModel + UiState, UDF, repositories, offline-first, modularization. |
| **dependency-injection** | `architecture-and-design/dependency-injection` | Hilt setup, modules, `@Binds` vs `@Provides`, components and scopes, singletons, qualifiers, assisted injection, test replacement. |
| **oop-and-abstraction** | `architecture-and-design/oop-and-abstraction` | SOLID in Kotlin, interfaces vs abstract vs sealed, composition over inheritance, singleton pitfalls, stable/frozen abstractions, immutability, design patterns. |
| **concurrency-and-data** | `architecture-and-design/concurrency-and-data` | Coroutines, structured concurrency, Flow/StateFlow, lifecycle-aware collection, Room, DataStore, Retrofit, WorkManager. |
| **android-testing** | `architecture-and-design/android-testing` | Unit tests with fakes, coroutine tests, Turbine, Compose UI tests, Hilt tests, screenshot tests. |

**Related:** UI aesthetics, anti-slop review, and platform-neutral mobile UX design (flows, navigation choice, prototypes) → `design-and-ui-systems`. General engineering principles → `engineering-principles`. Security → `security-guard-suite`.

---

## Defaults

- Kotlin, Jetpack Compose, Material 3, single-activity, Navigation Compose, Hilt, coroutines + Flow, Room, DataStore, Retrofit or Ktor. Gradle version catalogs (`libs.versions.toml`).
- Check the project's existing stack, `minSdk`, and library versions first; follow them over these defaults.
- Look up current API signatures in official Android documentation (developer.android.com) when unsure. Compose and AndroidX APIs change between releases.
- Architecture is a means: a 3-screen app does not need a domain layer, multi-module build, or use-case classes. Add layers when they remove real duplication or coupling.
