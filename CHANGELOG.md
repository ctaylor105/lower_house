# Changelog

What changed in each release of lowerhouse, for the projects that use it. Changes merged since the last release are
listed under Unreleased; releasing turns that into the next version, whose number matches
`src/lowerhouse/__init__.py`, the README and the git tag (`v<version>`). How releases are made is in CLAUDE.md.

## Unreleased

## 0.3.0 (2026-12-22)

- Added: `KeyedCache` and the `Keyed` mixin (`lowerhouse.mixins.keyed`): one instance per key within an owner,
  e.g. one node per position within one structure. Optionally holds instances by weak reference.
- Fixed: `lowerhouse.mixins.extendable` (and so `lowerhouse.mixins.singleton`) imported `src.lowerhouse...` and
  could not be imported from an installed lowerhouse; a new test imports every module the way an installed copy
  does.

## 0.2.0 (2026-12-22)

- Changed: `PluginFinder` raises `PluginImportError` (an `ImportError`) naming the plugin module and the cause when a
  plugin module fails to import, instead of silently skipping it. It still skips, with a warning, a file whose own
  module name can't be imported from the finder's root folder.
- Fixed: a plugin class with no `__init__` of its own failed to be created on lookup ("takes no arguments"); it is
  now created without the object.
- Fixed: `variable_radius_ellipse_to_cartesian_components` used the wrong quadrant's radii (0–90° took the negative
  x radius) and ignored radians when working out the quadrant.
- The version is written once (`lowerhouse.__version__`); project docs, changelog and release tests added.

## 0.1.2 (2025-12-22)

- Plugin containers, `PluginFinder`, file helpers, collections, mixins and maths helpers, as built so far.
