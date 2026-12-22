# lowerhouse

The owner's shared helper package: plugin containers and plugin discovery, file helpers, collections, mixins and
small maths helpers, used by the owner's other projects (structures, moveright).

**Version 0.3.0** (see [CHANGELOG.md](CHANGELOG.md)), in development.

## Setup (development)

Packages come from the local devpi server at `http://localhost:3141/chris/dev/+simple/` (which mirrors PyPI), as set
in pip's configuration.

```bash
python3.14 -m venv venv
venv/bin/pip install -e ".[dev]"
```

The tests also run without installing the package: pytest puts `src/` on the path (`pyproject.toml`).

## Run

This is a library: "running" it means the tests.

```bash
venv/bin/python -m pytest -q                       # tests
venv/bin/python scripts/gen_workflow_docs.py       # regenerate docs/workflows.md after code changes
```

## Release

Other projects install lowerhouse from devpi, so a release is an upload there (see CLAUDE.md, Releases and versions):

```bash
venv/bin/python -m build                                       # dist/lowerhouse-x.y.z.tar.gz and .whl
~/Developer/devpi/venv/bin/devpi use http://localhost:3141/chris/dev
~/Developer/devpi/venv/bin/devpi login chris                   # the owner types the password
~/Developer/devpi/venv/bin/devpi upload dist/lowerhouse-x.y.z*
```

## Packages

| Package | What it holds | Key names |
|---|---|---|
| `plugin` | Plugin containers (a plugin class registered per object type) and import-time plugin discovery | `PluginContainer`, `register`, `PluginFinder`, `PluginImportError`, `PluginCache` |
| `helpers` | File search and paths, dict and iterable helpers, decorators | `find`, `get_cls_parent_path`, `match_parent_dir`, `get_csv_data`, `decorate_methods` |
| `collections` | Dicts and sets with custom hashing, weak lists | `CustomHashDict`, `CustomHashSet`, `OrderedSet`, `WeakList` |
| `mixins` | Copying, singletons, one instance per key, extendable classes | `Copyable`, `Singleton`, `Cached`, `KeyedCache`, `Extendable` |
| `maths` | Rounding, ellipse geometry, graphs | `sigfig`, `variable_radius_ellipse_to_cartesian_components`, `Graph` |
| `logging` | Memory use monitor | `MemoryMonitor` |

## Layout

```
src/lowerhouse/          the package (see Packages above)
tests/                   pytest suite, one folder per package
scripts/                 workflow docs generator (not part of the package)
docs/architecture.md     modules, plugin system, rules, tests, known limitations
docs/workflows.md        workflows traced to file:line (generated)
docs/roadmap.md          planned changes and decisions
```
