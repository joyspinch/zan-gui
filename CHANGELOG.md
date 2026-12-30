# Changelog

All notable changes to **Zan.Gui** are documented in this file.

## [Unreleased]

### Changed
- Shared control metrics, explicit zero insets and gaps, and consistent measurement for feedback, workflows and overlays. See the [component reference](docs/COMPONENTS.md).
- The theme picker lists porcelain, obsidian, songyan, qijin, zhusha and slate. Six compatibility keys remain resolvable. Keep saved theme keys instead of picker indices.
- Qijin uses a lacquer surface, a gold inner rim, reflective primary buttons and moving edge highlights. Slate uses brushed surfaces. Local CSS can specify a flow period or disable it. Static decoration preserves functional progress indicators.

### Fixed
- Generated windows in application namespaces can initialize CSS themes without accessing internal fields. Upgrade the package and `zan-gui-gen` together.
- The idle-wait regression explicitly checks both active and low-frequency widget intervals.

## [1.0.0] - 2026-12-18

### Added
- Standalone package repository release with explicit GitHub `source` dependency declarations in `zan.pkg`.
- S7 capability manifest declaration (`capabilities`: `Clipboard`, `File`, `Native`, `Process`, `Registry`).
- GitHub Actions package governance CI workflow (`.github/workflows/ci.yml`).
