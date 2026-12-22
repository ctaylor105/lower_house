"""The workflow traces in docs/ must point at code that exists (re-run scripts/gen_workflow_docs.py after moves)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))

import gen_workflow_docs  # noqa: E402
import workflow_map  # noqa: E402


def test_every_step_resolves():
    workflows = workflow_map.resolve()   # raises with a list of broken steps
    assert all(s.line > 0 for w in workflows for s in w.steps)
    assert len({w.id for w in workflows}) == len(workflows)


def test_generated_docs_are_up_to_date():
    workflows = workflow_map.resolve()
    current = json.loads((ROOT / 'docs' / 'workflows.json').read_text())
    assert current == gen_workflow_docs.to_json(workflows), \
        'docs/workflows.* are stale: run venv/bin/python scripts/gen_workflow_docs.py'
