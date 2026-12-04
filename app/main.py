"""
AgentOS Entrypoint
==================
"""

from os import getenv
from pathlib import Path
from typing import Any

from agno.compaction import Compaction
from agno.job_queue import QueueConfig
from agno.os import AgentOS, CompanyConfig, OSManager
from agno.os.authz import PLATFORM, READ, RUN, Authorization, Role, UserDirectory
from agno.tools.github import GithubTools

from agents.coding_agents import create_claude_agent, create_codex_agent
from app.company import goals
from app.interfaces import attach_interfaces, mcp_auth
from app.registry import get_web_tools, registry, shared_knowledge, shared_learning, shared_notes
from app.settings import super_agent_model
from db import get_postgres_db
from workflows.merge_ready import merge_ready_instructions, merge_ready_workflows

runtime_env = getenv("RUNTIME_ENV", "prd")
agentos_url = getenv("AGENTOS_URL", "http://127.0.0.1:8000")
agentos_root = Path(__file__).resolve().parent.parent
# With github_token set, Super Agent can access GitHub. Read only.
github_token = getenv("GITHUB_READ_TOKEN") or getenv("GH_TOKEN")
db = get_postgres_db()

# Every user gets the member role with read and run permissions.
# Super Agent requires privileged permissions.
# Give a user the platform role (in user management) to give them Super Agent access.
member = Role("member", scopes=[*READ, *RUN])
platform = Role("platform", scopes=[*READ, *RUN, *PLATFORM])

agents: list[Any] = [
    create_claude_agent(),
    create_codex_agent(),
]

# "PR to merge-ready": registered when both coding agents above are enabled and run in sandboxes.
workflows = merge_ready_workflows(agents)

# Additional instructions for Super Agent.
# This is where you teach it how your company works.
CHANGELOG = """\
Keep changelog.md in your notes, a short log of what changed on this AgentOS. Add one dated line
each time something is built, changed or finished here: a new agent, an upgrade,
a Routine that was added or paused. Keep the latest 20 lines and drop older ones.
When the file does not exist yet, create it: one dated line that says this AgentOS was set
up, with the agents, Goals and Routines it starts with. When asked what is new or what
changed, read that file and also check what is waiting for a decision, then answer from both.
"""

super_agent_instructions = "\n\n".join(
    text
    for text in [
        CHANGELOG,
        # What Super Agent is told about the merge-ready workflow, when it is registered.
        merge_ready_instructions(workflows),
    ]
    if text
)

agent_os = AgentOS(
    # Platform components
    agents=agents,
    workflows=workflows or None,
    registry=registry,
    filesystem=[shared_notes],
    knowledge=[shared_knowledge],
    # Platform configuration
    db=db,
    mcp=True,
    tracing=True,
    scheduler=True,
    queue=QueueConfig(durable=True, db=db),
    scheduler_base_url=agentos_url,
    config=str(agentos_root / "app" / "config.yaml"),
    # Super Agent
    manager=OSManager(
        model=super_agent_model(),
        instructions=super_agent_instructions,
        # The tools Super Agent can use itself: web search, and GitHub tools when a token is set.
        tools=[
            *get_web_tools(),
            *([GithubTools(access_token=github_token, read_only=True)] if github_token else []),
        ],
        root=agentos_root,
        notes=shared_notes,
        learning=shared_learning,
        # A long conversation is summarized if it's over 100,000 tokens at the start of the run.
        # A request that the model refuses as too long is summarized and sent again.
        compaction=Compaction(compact_at_tokens=100_000, on_context_overflow=True),
    ),
    # CompanyOS
    company=CompanyConfig(
        goals=goals,
        model=super_agent_model(),
    ),
    # Who can use the platform
    user_isolation=True,
    mcp_auth=mcp_auth(agentos_url),
    user_directory=UserDirectory(default_role=member),
    authorization=Authorization(roles=[member, platform]) if runtime_env != "dev" else False,
)
attach_interfaces(agent_os)
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="app.main:app", host="127.0.0.1", port=8000, reload=False)
