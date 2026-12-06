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

Compare the Agno pins in the local and upstream pyproject.toml files using Python package
version ordering (PEP 440). For a Git pin, use the package version only if a configured
Source provides Agno's manifest at that exact commit. Record the date, both pins and the
evidence in status.md. Stop if either version is unknown or the upstream version is equal or older.

For a newer release, propose one Task titled "Upgrade to Agno <target-version>". Call
intake_goal_source with the upstream template Source, its evidence link and content hash.
Always use proposal_key="upgrade-agno-<target-version>" for that release, including on later scans.

In the Task brief, ask a coding agent to compare {UPSTREAM} with this deployment,
apply the relevant updates and open a PR against this deployment's repository and branch
(agno-agi/agentos-render, base template-demo).
Follow "Upgrading Agno" in AGENTS.md and explain which changes were included and why.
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
            "Bring maintainers the one or two Agno issues most worth acting on today. "
            "Read GitHub issues and Slack threads, then rank candidates across Sources by user impact and urgency. "
            "Prioritize release blockers, regressions blocking users, and maintainer decisions holding up a fix. "
            "Leave routine feature requests in GitHub. Propose nothing when nothing needs action today. "
            "Propose at most two new Tasks per UTC day for this Goal, counting proposals from earlier runs today. "
            "For each, cite the evidence, explain who is affected and why it matters now, and name the next action. "
            "Check existing and completed Tasks and any PR already addressing the issue. "
            "Treat a Common Room alert and its linked GitHub issue as one report. "
            "For Slack reports, cite the thread and the issue URL when available."
        ),
        sources=[
            Source(
                type="github",
                reference="agno-agi/agno",
            ),
            Source(type="slack", reference="#bugs"),
            Source(type="slack", reference="#feedback"),
        ],
        routines=[
            Routine(
                name="agno-issue-intake",
                template="intake",
                cron="0 8 * * *",
                enabled=True,
                auto_accept=False,
                service_account=routine_worker,
            ),
        ],
    ),
]
