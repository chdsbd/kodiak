"""
Tests for dependabot PRs.
"""

from __future__ import annotations

import pytest

from kodiak.dependencies import (
    _compare_versions,
    _extract_versions,
    dep_version_from_title,
    dep_versions_from_dependabot_pr_body,
    dep_versions_from_pr,
)
from kodiak.tests.dependencies.test_dependencies import FakePR


@pytest.mark.parametrize(
    "title,version,upgrade",
    [
        (
            "Bump pip from 20.2.4 to 20.3 in /.github/workflows",
            ("20.2.4", "20.3"),
            "minor",
        ),
        ("Bump lodash from 4.17.15 to 4.17.19", ("4.17.15", "4.17.19"), "patch"),
        ("Update tokio requirement from 0.2 to 0.3", ("0.2", "0.3"), "minor"),
        (
            "Bump jackson-databind from 2.9.10.1 to 2.10.0.pr1 in /LiveIngest/LiveEventWithDVR",
            ("2.9.10.1", "2.10.0.pr1"),
            "minor",
        ),
        (
            "Bump commons-collections from 4.0 to 4.1 in /eosio-explorer/Quantum",
            ("4.0", "4.1"),
            "minor",
        ),
        (
            "[Snyk] Security upgrade engine.io from 3.5.0 to 4.0.0",
            ("3.5.0", "4.0.0"),
            "major",
        ),
        (
            "Bump actions/checkout from v2 to v3",
            ("v2", "v3"),
            "major",
        ),
        (
            "Bump actions/cache from v2.1.6 to v2.1.7",
            ("v2.1.6", "v2.1.7"),
            "patch",
        ),
        ("Bump lodash", None, None),
        ("Bump lodash to 4.17.19", None, None),
        ("Bump lodash from 4.17.15 to", None, None),
    ],
)
def test_extract_versions(
    title: str, version: tuple[str, str] | None, upgrade: str | None
) -> None:
    assert _extract_versions(title) == version
    assert dep_version_from_title(title) == upgrade
    assert dep_versions_from_pr(FakePR(title=title, body="")) == upgrade


@pytest.mark.parametrize(
    "old_version, new_version, change",
    [
        ("20.2.4", "20.3", "minor"),
        ("4.17.15", "4.17.19", "patch"),
        ("0.2", "0.3", "minor"),
        ("2.9.10.1", "2.10.0.pr1", "minor"),
        ("4.0", "4.1", "minor"),
        ("1.5", "2.0", "major"),
        ("v2", "v3", "major"),
        ("v2.1.6", "v2.1.7", "patch"),
        ("1.0.0", "1.0.0", None),
        ("v1.0.0", "1.0.0", None),
        ("feb", "may", None),
    ],
)
def test_compare_versions(
    old_version: str, new_version: str, change: str | None
) -> None:
    assert _compare_versions(old_version=old_version, new_version=new_version) == change


@pytest.mark.parametrize(
    "body,upgrade",
    [
        ("Updates `lodash` from 4.17.15 to 4.17.19", "patch"),
        (
            "Updates `lodash` from 4.17.15 to 4.17.19 in /packages/client",
            "patch",
        ),
        (
            "Bumps [lodash](https://github.com/lodash/lodash) from 4.17.15 to 4.17.19.",
            "patch",
        ),
        ("Bumps actions/checkout from v2 to v3", "major"),
        ("Bumps actions/cache from v2.1.6 to v2.1.7", "patch"),
        ("Updates `lodash` from 4.17.19 to 4.17.19", None),
        (
            "Updates `jest` from 29.1.1 to 29.1.2\n"
            "Updates `@types/node` from 18.0.0 to 18.1.0 in /packages/client",
            "minor",
        ),
    ],
)
def test_dep_versions_from_dependabot_pr_body(body: str, upgrade: str | None) -> None:
    assert dep_versions_from_dependabot_pr_body(body) == upgrade
