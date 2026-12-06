"""
CompanyOS
=========
"""

import re
import tomllib
from pathlib import Path

from agno.company import Goal, Routine, Source

ROOT = Path(__file__).resolve().parents[1]
# The upstream template for this AgentOS.
UPSTREAM = "https://github.com/agno-agi/agentos-render"
UPSTREAM_PIN = "https://raw.githubusercontent.com/agno-agi/agentos-render/main/pyproject.toml"


def agno_version_sources() -> list[Source]:
    """Let the Routine read the package version at this template's exact Agno commit."""
    with (ROOT / "pyproject.toml").open("rb") as manifest:
        dependencies = tomllib.load(manifest)["project"]["dependencies"]
    for dependency in dependencies:
        pin = re.search(
            r"git\+https://github\.com/agno-agi/agno\.git@([0-9a-f]{40})#subdirectory=libs/agno$", dependency
        )
        if pin:
            url = f"https://raw.githubusercontent.com/agno-agi/agno/{pin[1]}/libs/agno/pyproject.toml"
            return [Source(type="website", reference=url)]
    return []


# These instructions are saved when the Routine is first created.
# After that, edit the Routine in the Company page.
MAINTENANCE = f"""\
Check whether the upstream template for this AgentOS is on a newer Agno version.

Read the Agno dependency in this repository's pyproject.toml from the local Source and in
the upstream template's pyproject.toml from its website Source. An exact release pin (==)
gives the package version. For a Git SHA, read [project].version in agno-agi/agno's
libs/agno/pyproject.toml at that exact commit from a configured Source. A different SHA
alone does not establish a newer version. If either pin lacks comparable version evidence,
write the date, the pins and what could not be resolved to the Goal's status.md, then stop.

Compare the package versions using Python package version ordering (PEP 440). Record
the date, both versions and their evidence in status.md. If the target is equal or older,
stop. Only for a newer target, use intake_goal_source on the upstream template's
pyproject.toml Source with its evidence link and content hash. Submit one Task with
proposal_key="upgrade-agno-<target-version>" (for example, "upgrade-agno-3.3.2").
Use that same Source and version key on every run, even if the date, installed pin,
title, wording or evidence hash changes.

Title the proposed Task "Upgrade to Agno <target-version>" and give it this brief:
clone {UPSTREAM}, list what changed since this repository's Agno version, take the
changes that are useful, and open a pull request that mentions the updates, what was
left out and why. Follow "Upgrading Agno" in AGENTS.md. This work changes a repository,
so it needs a coding agent.

Propose nothing else.
"""

goals = [
    Goal(
        id="this-agentos",
        name="AgentOS maintenance",
        objective="Keep this AgentOS up to date with its upstream template.",
        sources=[
            Source(type="website", reference=UPSTREAM_PIN),
            Source(type="git", reference=str(ROOT)),
            *agno_version_sources(),
        ],
        routines=[
            # This routine runs on Agno's default routine executor: `miniagent`.
            Routine(
                enabled=True,
                auto_accept=False,
                # Mondays at 9am UTC.
                cron="0 9 * * 1",
                instructions=MAINTENANCE,
                name="agentos-maintenance",
            ),
        ],
    ),
    Goal(
        id="agno-issue-triage",
        name="Agno product triage",
        objective=(
            "Find a concrete next step for reproducible bugs, recurring feedback with examples, or release decisions. "
            "Read the full Slack thread or GitHub issue body. Skip vague suggestions and sentiment alone. "
            "Check this Goal's Tasks across all statuses for the GitHub issue URL or the same problem and next step. "
            "A Common Room repost supports the original report. Leave an existing Task alone. "
            "If the card is the first actionable report, cite its Slack permalink as evidence and include "
            "the linked GitHub issue URL in the brief so later reports can be matched."
        ),
        sources=[
            Source(
                type="github",
                reference="agno-agi/agno",
                config={"kinds": ["issues"], "state": "open", "labels": ["bug"], "days": 2},
            ),
            Source(type="slack", reference="#bugs"),
            Source(type="slack", reference="#feedback"),
            Source(type="slack", reference="#alert-social-listening"),
        ],
        routines=[
            Routine(
                name="agno-product-intake",
                template="intake",
                cron="0 * * * *",
                enabled=True,
                auto_accept=False,
            ),
        ],
    ),
]
