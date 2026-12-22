# lowerhouse: code review guide

A map of the code as of version 0.2.0. It covers what each module does, how the plugin system
works, where each rule is enforced, the tests, and known limitations. Update it in the same change as the code.

About 1,800 lines of library code in `src/lowerhouse/`, one test folder per package in `tests/`.

---

## 1. Shape of the package

A flat set of independent helper packages. None imports from the projects that use lowerhouse. Inside it, only
`plugin` depends on another package (`helpers.file_helpers.find` and `get_file_path`).

| Used by | What it uses |
|---|---|
| structures | `plugin.plugin_container` (`register`, `PluginContainer`, `PluginFinder`), `helpers.file_helpers` (`get_cls_parent_path`, `match_parent_dir`), `maths.rounding.sigfig` |
| moveright | `maths.geometry.ellipse` |

---

## 2. Modules

| Module | Purpose | Key names |
|---|---|---|
| `plugin/plugin_container.py` | Plugin registry, lookup by object type, import-time discovery | `PluginContainer`, `register`, `direct_register`, `delete`, `get_plugins`, `PluginFinder`, `PluginImportError`, `find_plugins`, `ExistingModuleLoader` |
| `plugin/plugin_cache.py` | Caches plugin instances | `PluginCache` |
| `helpers/file_helpers.py` | Glob search, paths of a class's file, CSV reading | `find`, `get_cls_file_path`, `get_cls_parent_path`, `match_parent_dir`, `get_file_path`, `write_to_file`, `get_csv_data` |
| `helpers/dictionary.py`, `iterable.py`, `text_helpers.py` | Dict set-operations, iterable conversions, placeholder text | `intersect`, `difference`, `extend`, `get_tuple`, `replace_placeholder` |
| `helpers/batch_decorators.py`, `cache_decorators.py` | Decorate every method of a class; cache an object attribute | `decorate_methods`, `class_decorator`, `cache_ojb_attr` |
| `collections/` | Custom-hash dict and sets, ordered set, weak list | `CustomHashDict`, `CustomHashSet`, `WeakCustomHashSet`, `OrderedSet`, `WeakList` |
| `mixins/` | Copying, singletons and cached instances, one instance per key within an owner, extendable classes | `Copyable`, `Singleton`, `Cached`, `KeyedCache`, `Keyed`, `Extendable`, `Extension` |
| `maths/` | Significant-figure rounding, ellipse geometry, graphs | `sigfig`, `variable_radius_ellipse_to_cartesian_components`, `Graph` |
| `logging/memory_monitor.py` | Process memory use | `MemoryMonitor` |

---

## 3. The plugin system

Workflows W1–W3 in [`docs/workflows.md`](workflows.md) trace it to `file:line`.

- **Registry.** `_plugins` is one module-level dict: container class → {object type → plugin class}. `@register(Type,
  Container)` adds an entry when the plugin's module is imported (W1). It also sets `plugin.obj_init`: False when the
  plugin has no `__init__` of its own or one taking only `self`, so it is created without arguments; otherwise it is
  created with the object and any extra arguments.
- **Lookup.** `Container(obj, *args)` returns a plugin *instance* (W2): for each class in the container's MRO, then
  each class in `type(obj).__mro__`, the first registered plugin wins, so a plugin registered for a base type serves
  its subclasses and a child container inherits its parent's plugins. `None` when nothing matches.
- **Discovery.** `PluginFinder(root, dirs)` (inserted at the front of `sys.meta_path`) runs on every submodule
  import. In the package being imported it finds folders whose names contain one of `dirs` and imports every module
  in them under `root`, so their `@register` decorators run before the caller needs them (W3). A plugin module that
  fails to import raises `PluginImportError` naming the module and the cause; a file whose own module name can't be
  imported from `root` is skipped with a warning.

---

## 4. Where each rule is enforced

| Rule | Enforced in |
|---|---|
| Version written once | `src/lowerhouse/__init__.py`; `tests/test_release.py` |
| A broken plugin stops the program instead of vanishing | `PluginFinder.find_spec` (`PluginImportError`); `tests/plugin/test_plugin_finder_errors.py` |
| Workflow docs match the code | `tests/test_workflow_map.py` |
| Every module imports from an installed copy (no `src.` imports) | `tests/test_imports.py` |

---

## 5. Tests

| File | Tests | Covers |
|---|---|---|
| `mixins/test_extensions.py` | 48 | extendable classes |
| `collections/test_dictionary.py` | 17 | custom-hash dict |
| `plugin/test_plugin.py` | 17 | register, lookup, containers, plugins without `__init__` |
| `maths/test_graph.py` | 9 | graphs |
| `maths/test_ellipse.py` | 8 | ellipse components, quadrants |
| `collections/test_sets.py` | 5 | custom-hash and ordered sets |
| `mixins/test_keyed.py` | 6 | one instance per key, separate caches, weak holding |
| `mixins/test_copy.py` | 5 | copying |
| `helpers/test_file_helpers.py` | 4 | find, class paths |
| `plugin/test_plugin_finder_errors.py` | 4 | `PluginFinder` raising on broken plugins |
| `test_imports.py` | 1 | every module imports from `src/` alone, as when installed |
| `test_release.py` | 3 | version agrees across `__init__`, pyproject, README, CHANGELOG |
| `helpers/test_cache_decorators.py` | 2 | attribute cache |
| `plugin/test_plugin_finder.py` | 2 | `PluginFinder` imports plugin modules |
| `test_workflow_map.py` | 2 | workflow steps resolve; generated docs up to date |
| `collections/test_lists.py` | 0 | (empty) |

---

## 6. Known limitations

1. **`PluginFinder` state is class-level.** `PluginFinder(root, dirs)` returns the class itself with `root_dir`,
   `search_dirs` and `import_paths` set on it, so a second finder in the same process replaces the first one's
   settings. Fine while one project per process uses it.
2. **`PluginFinder` runs on every submodule import** in the process and globs the imported package's folder each
   time; only modules under `root_dir` are ever imported.
3. **Plugin folders match by substring**: a search name of `analysis` also matches a folder called `reanalysis`.
4. **Nested discovery stops early.** If a plugin import triggers another search while a folder is still being
   imported, that nested search stops at the first folder already seen (`break`). The outer search carries on, so all
   folders are still imported; changing it to `continue` could change import order, so it is left as is.
5. **One global registry.** Plugins registered in one test stay registered for the rest of the session.
6. **`collections/test_lists.py` has no tests.**
