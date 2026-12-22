"""The version is written once (src/lowerhouse/__init__.py) and quoted in a few places that must agree with it.

Every ship is a release (see CLAUDE.md): changes are listed under "## Unreleased" in CHANGELOG.md until then, and the
release commit bumps __version__ and the README line and turns Unreleased into a dated entry.
"""
import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
__version__ = pytest.importorskip('lowerhouse').__version__   # skipped until the package exists


def test_version_is_semantic():
    assert re.fullmatch(r'\d+\.\d+\.\d+', __version__)


def test_pyproject_reads_the_version_from_the_package():
    """No second copy to forget: setuptools takes it from lowerhouse.__version__."""
    path = ROOT / 'pyproject.toml'
    if not path.exists():
        pytest.skip('no pyproject.toml yet')
    project = tomllib.loads(path.read_text())
    assert 'version' not in project['project'] and 'version' in project['project'].get('dynamic', [])
    assert project['tool']['setuptools']['dynamic']['version'] == {'attr': 'lowerhouse.__version__'}


def test_readme_and_changelog_name_this_version():
    assert f'**Version {__version__}**' in (ROOT / 'README.md').read_text()
    changelog = (ROOT / 'CHANGELOG.md').read_text()
    headings = re.findall(r'^## (\d+\.\d+\.\d+) \(\d{4}-\d{2}-\d{2}\)$', changelog, re.M)
    assert headings and headings[0] == __version__, 'CHANGELOG.md: the newest release must be the current version'
    sections = re.findall(r'^## (.+)$', changelog, re.M)
    assert sections.count('Unreleased') <= 1 and 'Unreleased' not in sections[1:], \
        'CHANGELOG.md: one "## Unreleased" section, at the top'
