"""
Company
=======
"""

from pathlib import Path

from agno.company import Goal, Routine, Source

# The template this AgentOS was made from. The Routine reads its version from here.
UPSTREAM = "https://raw.githubusercontent.com/agno-agi/agentos-render/main/pyproject.toml"

# The instructions are saved when the Routine is first created. After that, edit the Routine
# in the Company page.
MAINTENANCE = """\
Check whether the template this AgentOS was made from has a newer version.

Compare `version` in this repository's pyproject.toml with `version` in upstream's
pyproject.toml. If upstream's is not newer, stop: propose nothing and message nobody.

If it is newer, propose one Task, "Upgrade to version <version>", with this brief:
fetch upstream, list what changed since this repository's version, take the changes
that are useful here, and open a pull request that says what was taken, what was left
out and why. When the Agno pin changes, follow "Upgrading Agno" in AGENTS.md. This
work changes a repository, so it needs a coding agent.

Propose nothing else.
"""

goals = [
    Goal(
        id="this-agentos",
        name="AgentOS maintenance",
        objective="Keep this AgentOS up to date with the template it was made from.",
        sources=[
            Source(type="website", reference=UPSTREAM),
            Source(type="git", reference=str(Path(__file__).resolve().parents[1])),
        ],
        routines=[
            # This routine runs on Agno's default routine executor: `miniagent`.
            Routine(
                name="agentos-maintenance",
                # Mondays at 09:00 UTC.
                cron_expr="0 9 * * 1",
                instructions=MAINTENANCE,
                enabled=True,
                auto_accept=False,
            ),
        ],
    ),
]
