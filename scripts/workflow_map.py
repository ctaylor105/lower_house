"""lowerhouse's workflows as step-by-step traces through the code (source for docs/workflows.md).

Each step names a file (relative to SRC) and a function (``Class.method``; nested handlers as ``outer.inner``).
Decision steps also give ``at``: text from the line where the decision is made. ``resolve()`` finds the real line
numbers from the source, so the traces stay correct when code moves; tests/test_workflow_map.py fails if a step points
at something that no longer exists.

Step kinds: entry (what the user does / the route), call, decide (a branch), api (external request),
db (database read/write), ui (what appears on screen).

Add a workflow when you add a feature; update it when the code it passes through changes. Then run
``venv/bin/python scripts/gen_workflow_docs.py``.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path

TITLE = 'lowerhouse'
SRC = Path(__file__).resolve().parent.parent / 'src' / 'lowerhouse'


@dataclass
class Step:
    file: str
    func: str
    note: str
    depth: int = 0
    kind: str = 'call'
    at: str | None = None                  # text on the decision line (decide steps) or a line to point at
    branches: list[tuple[str, str]] = field(default_factory=list)
    line: int = 0                          # filled in by resolve()


@dataclass
class Workflow:
    id: str
    title: str
    group: str
    trigger: str
    summary: str
    steps: list[Step]


def S(file, func, note, depth=0, kind='call', at=None):
    """A step."""
    return Step(file, func, note, depth, kind, at)


def D(file, func, at, question, branches, depth=0):
    """A decision: ``question`` asked at the line containing ``at``; branches are (condition, outcome) pairs."""
    return Step(file, func, question, depth, 'decide', at, list(branches))


WORKFLOWS: list[Workflow] = [
    Workflow('W1', 'Register a plugin', 'Plugins', '`@register(ModelType, Container)` on a plugin class',
             'Records the plugin class against each parent type in the container\'s table, and whether it is created '
             'with the looked-up object.', [
                 S('plugin/plugin_container.py', 'register', 'Entry point: the decorator factory', kind='entry'),
                 D('plugin/plugin_container.py', 'register._register', 'if plugin.__init__ is object.__init__',
                   'Does the plugin have no __init__ of its own, or one taking only self?',
                   [('yes', 'obj_init = False: created with no arguments'),
                    ('no', 'obj_init = True: created with the object (and any extra arguments)')], 1),
                 S('plugin/plugin_container.py', 'register._register', '_plugins[container][parent] = plugin', 1,
                   at='_plugins[container][_cls] = plugin'),
             ]),
    Workflow('W2', 'Look up a plugin', 'Plugins', '`Container(obj, *args)`',
             'Calling a container returns an instance of the plugin registered for the object\'s type, searching the '
             'container\'s parents and the object type\'s MRO.', [
                 S('plugin/plugin_container.py', 'PluginContainer.__new__', 'Entry point', kind='entry'),
                 S('plugin/plugin_container.py', 'PluginContainer.get_plugin',
                   'For each container in its MRO, for each class in type(obj).__mro__: first registered plugin wins', 1),
                 D('plugin/plugin_container.py', 'PluginContainer.get_plugin', 'if plugin_cls.obj_init:',
                   'Is the plugin created with the object?',
                   [('yes', 'plugin_cls(obj, *args, **kwargs)'), ('no', 'plugin_cls()')], 2),
                 S('plugin/plugin_container.py', 'PluginContainer.get_plugin', 'Nothing registered: None', 1,
                   at='return None'),
             ]),
    Workflow('W3', 'Discover plugin modules', 'Plugins',
             '`sys.meta_path.insert(0, PluginFinder(root, dirs))`, then any import under root',
             'On each package import, imports every module in that package\'s plugin folders so their @register '
             'decorators run. A plugin that fails to import raises PluginImportError.', [
                 S('plugin/plugin_container.py', 'PluginFinder.find_spec', 'Entry point: called by the import system',
                   kind='entry'),
                 S('plugin/plugin_container.py', 'PluginFinder.find_spec',
                   'Folders in the imported package whose names contain a search_dirs entry', 1,
                   at='plugins.extend(find('),
                 D('plugin/plugin_container.py', 'PluginFinder.find_spec', 'if _path in cls.import_paths:',
                   'Has this folder been imported already (e.g. a nested import)?',
                   [('yes', 'stop scanning in this call'), ('no', 'record it and import its modules')], 1),
                 S('plugin/plugin_container.py', 'PluginFinder.find_spec',
                   'Module name built from its path relative to root_dir; __init__.py skipped', 2,
                   at="full_name = '.'.join(parts)"),
                 D('plugin/plugin_container.py', 'PluginFinder.find_spec', 'if _is_own_name(error, full_name):',
                   'Import failed because the module\'s own name (or a parent package) can\'t be found?',
                   [('yes', 'not importable from root_dir: warning, skipped'),
                    ('no (any other error)', 'PluginImportError naming the plugin and the cause')], 2),
                 S('plugin/plugin_container.py', 'PluginFinder.find_spec',
                   'Already imported: return its spec with ExistingModuleLoader so it isn\'t loaded twice', 1,
                   at='spec.loader = ExistingModuleLoader()'),
             ]),
]


# ------------------------------------------------------------------ resolver

def _index(path: Path) -> dict[str, tuple[int, int]]:
    """Qualified name -> (first line, last line) for every function/class, including nested handlers."""
    tree = ast.parse(path.read_text())
    out: dict[str, tuple[int, int]] = {}

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + child.name
                out.setdefault(name, (child.lineno, child.end_lineno))
                visit(child, name + '.')
            else:
                visit(child, prefix)  # defs inside with/if/try blocks

    visit(tree, '')
    return out


def resolve(src: Path = SRC) -> list[Workflow]:
    """Fill in each step's line number. Raises ValueError listing every step that can't be found."""
    errors, cache = [], {}
    for wf in WORKFLOWS:
        for step in wf.steps:
            path = src / step.file
            if step.file not in cache:
                if not path.exists():
                    errors.append(f'{wf.id}: no file {step.file}')
                    continue
                cache[step.file] = (_index(path), path.read_text().splitlines())
            index, lines = cache[step.file]
            if step.func not in index:
                errors.append(f'{wf.id}: no {step.func} in {step.file}')
                continue
            first, last = index[step.func]
            step.line = first
            if step.at:
                hits = [n for n in range(first, last + 1) if step.at in lines[n - 1]]
                if not hits:
                    errors.append(f'{wf.id}: "{step.at}" not found in {step.file} {step.func}')
                else:
                    step.line = hits[0]
    if errors:
        raise ValueError('Workflow map is out of date:\n  ' + '\n  '.join(errors))
    return WORKFLOWS
