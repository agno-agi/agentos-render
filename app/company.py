"""
CompanyOS
=========
"""

import re
import tomllib
from pathlib import Path

from agno.company import Goal, Routine, Source
from packaging.requirements import Requirement

from app.auth import routine_worker

ROOT = Path(__file__).resolve().parents[1]
# The upstream template for this AgentOS.
UPSTREAM = "https://github.com/agno-agi/agentos-render"
UPSTREAM_PIN = "https://raw.githubusercontent.com/agno-agi/agentos-render/main/pyproject.toml"


def maintenance_sources(manifest: Path) -> list[Source]:
    sources = [
        Source(type="website", reference=UPSTREAM_PIN),
        Source(type="git", reference=str(manifest)),
    ]
    with manifest.open("rb") as file:
        dependencies = tomllib.load(file)["project"]["dependencies"]

    for dependency in dependencies:
        requirement = Requirement(dependency)
        if requirement.name.lower() != "agno" or not requirement.url:
            continue
        # A release pin gives its own version. For a Git pin, read the version at that commit.
        match = re.fullmatch(
            r"git\+https://github\.com/agno-agi/agno(?:\.git)?@([0-9a-fA-F]{40})(?:#.*)?", requirement.url
        )
        if match:
            sources.append(
                Source(
                    type="website",
                    reference=f"https://raw.githubusercontent.com/agno-agi/agno/{match[1]}/libs/agno/pyproject.toml",
                )
            )
    return sources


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
use {UPSTREAM} on main as the upstream reference. Apply the relevant changes in
this deployment's repository and open a pull request against its deployed branch
(agno-agi/agentos-render, base template-demo). Explain what changed and why.
Follow "Upgrading Agno" in AGENTS.md and assign the work to a coding agent.

Propose nothing else.
"""

goals = [
    Goal(
        id="this-agentos",
        name="AgentOS maintenance",
        objective="Propose an Agno upgrade when the upstream template pins a newer version than this deployment.",
        sources=maintenance_sources(ROOT / "pyproject.toml"),
        routines=[
            # This routine runs on Agno's default routine executor: `miniagent`.
            Routine(
                enabled=True,
                auto_accept=False,
                service_account=routine_worker,
                # Mondays at 9am UTC.
                cron="0 9 * * 1",
                instructions=MAINTENANCE,
                name="agentos-maintenance",
            ),
        ],
    ),
    Goal(
        id="agno-issue-triage",
        name="Agno issue triage",
        objective=(
            "Find Agno issues that need a fix or a decision from a maintainer. "
            "Read the GitHub issue or Slack thread and propose a Task when you can say what should happen next. "
            "Before proposing, check open and completed Tasks for the same issue, "
            "and look for a PR that already addresses it. "
            "Treat a Common Room alert and the GitHub issue it links to as one report. "
            "If you propose a Task from Slack, cite the thread and include the issue URL when available."
        ),
        sources=[
            Source(
                type="github",
                reference="agno-agi/agno",
            ),
            Source(type="slack", reference="#bugs"),
            Source(type="slack", reference="#feedback"),
            Source(type="slack", reference="#alert-social-listening"),
        ],
        routines=[
            Routine(
                name="agno-issue-intake",
                template="intake",
                cron="0 * * * *",
                enabled=True,
                auto_accept=False,
                service_account=routine_worker,
            ),
        ],
    ),
]
