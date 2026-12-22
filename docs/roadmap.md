# lowerhouse roadmap

Planned changes, with what has been decided so far. Each needs a plan approved by the owner before work begins.
When a change ships, move its decisions into `docs/architecture.md` and delete it here.

## 1. Plugin discovery by entry points

When the first plugin lives in a package of its own (planned: the structures flexibility-method engine), add Python
entry points as a second way to load plugins, beside `PluginFinder`.

- **Decided (2026-12-22, with structures):** keep `PluginFinder` for plugins inside a package; add entry points only
  when an external plugin package appears.
- **Open questions:** whether entry-point loading lives here or in each using project.

## 2. Small TODOs in the code

- `helpers/file_helpers.find`: search for short paths and segments of paths.
- `helpers/file_helpers.get_file_path`: use `find`.
