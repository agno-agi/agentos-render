# AgentOS: The Agent Platform for Your Company

AgentOS gives your company one place to build, run and manage its agents. Run coding agents like Claude Code and Codex, automate day-to-day work with custom agents and workflows, and build agents that serve your customers. AgentOS is open source, runs in your cloud and stores conversations and traces in your database.

## What's included

- **Super Agent.** The agent your team talks to about the platform. Ask it to build an agent, run one you already have or hand a task to the right agent.
- **CompanyOS** organizes large bodies of work into goals, projects and tasks. Your team approves tasks, tracks progress and reviews the results.
- **Custom agents, teams and workflows** for your team or your customers. Create them in Studio, write them in Python or ask Super Agent to build them for you.
- **Coding agents like Claude Code and Codex** take on the long tail of engineering work for your team. Run them from the AgentOS UI or an MCP client, or ask Super Agent to hand them a task.
- **Everything your agents need to do their work.** Agents can draw on company knowledge, remember past conversations, learn from experience, read and write files, and use tools to work with your systems.

Use the [AgentOS UI](https://os.agno.com) to chat with agents, inspect runs and traces, and track their work. This template runs locally with Docker and deploys to Render.

## Get started

Give this prompt to your coding agent:

```text
Help me set up my agent platform.

Clone https://github.com/agno-agi/agentos-render into a folder called agent-platform,
cd into it, and follow .agents/skills/setup-platform/SKILL.md.
```

It checks Docker is running, helps you configure your API key, starts the platform and tests Super Agent. If you've already cloned the repo, run the `/setup-platform` skill.

### Or run it yourself

You'll need Git, Docker, and an OpenAI API key.

```sh
git clone https://github.com/agno-agi/agentos-render agent-platform
cd agent-platform
cp example.env .env
```

Set `OPENAI_API_KEY` in `.env`, then start the platform:

```sh
docker compose up -d --build
```

Once [localhost:8000/docs](http://localhost:8000/docs) loads:

1. Sign in at [os.agno.com](https://os.agno.com).
2. Choose **Connect OS**, select a local connection, and enter `http://localhost:8000`.
3. Open **Super Agent** and tell it what you're working on.

### Connect Slack

Follow the [Slack interface setup](https://docs.agno.com/agent-platform/connect-slack).
Set `SLACK_BOT_TOKEN` and `SLACK_SIGNING_SECRET` on the API, and set
`AGENTOS_PROACTIVE_CHANNEL` to the reporting channel's ID or name. Invite the bot to
that channel. Everyone in it can read the Goal decisions Super Agent posts there,
including details of Tasks they may not be able to open in AgentOS. To act on a post,
reply in its thread and mention the bot.

## Skills

This codebase comes with skills that teach your coding agent how to work on your platform, from setting it up to deploying it. Ask it to run the one you need:

| When you want to | Run the skill |
| --- | --- |
| Set up the platform | [/setup-platform](.agents/skills/setup-platform/SKILL.md) |
| Turn on coding agents | [/setup-coding-agents](.agents/skills/setup-coding-agents/SKILL.md) |
| Build a new agent | [/create-agent](.agents/skills/create-agent/SKILL.md) |
| Change an agent: new tools, new behavior or a bug fix | [/extend-agent](.agents/skills/extend-agent/SKILL.md) |
| Write evals to test an agent | [/create-evals](.agents/skills/create-evals/SKILL.md) |
| Find out why an agent falls short and fix it | [/improve](.agents/skills/improve/SKILL.md) |
| Check the docs still match the code | [/review-and-improve](.agents/skills/review-and-improve/SKILL.md) |
| Deploy to Render | [/deploy-platform](.agents/skills/deploy-platform/SKILL.md) |

## Make this platform yours

Create an empty private repository on GitHub, then push this one to it:

```sh
git remote rename origin upstream
git remote add origin https://github.com/YOUR-ORG/YOUR-REPO.git
git push -u origin HEAD
```

Your code now lives in your repository. The template stays available as `upstream`, so you can pull its updates later.

## Update an existing maintenance Routine

The template saves Routine instructions on first creation. Before the next scheduled run,
open **Company → AgentOS maintenance → agentos-maintenance**. Compare its saved instructions
with the current `MAINTENANCE` text. From the updated checkout with dependencies installed, run

```sh
python -c 'from app.company import MAINTENANCE; print(MAINTENANCE, end="")'
```

If the saved instructions are stale, edit **Instructions** on that same Routine as a user
authorized to edit it and run Mini Agent. Use the printed text, preserving any intentional
deployment-specific instructions. Save and reopen the Routine. Verify the Git SHA comparison
rule and `upgrade-agno-<target-version>` key against the upstream template Source, then check
the Goal is active, the Routine is enabled for Monday at 09:00 UTC and auto-accept is off.

To check through the authenticated API, list `GET /company/routines?goal_id=this-agentos`
and take the `id` of the row with `routine_name` equal to `agentos-maintenance`.
Read `GET /company/routines/<id>`. The saved instructions are in `payload.message`
after the Goal prefix. To update them, send `PATCH /company/routines/<id>` with only
`{"instructions": "<full instruction text>"}`, then repeat the GET to verify the save.

The Goal includes Agno's package manifest at this template's pinned commit. If the upstream
template also uses a Git pin, check the Goal has a website Source for that exact SHA at
`https://raw.githubusercontent.com/agno-agi/agno/<full-sha>/libs/agno/pyproject.toml`
and add it if missing. This supplies the package version. Proposals always use the existing
upstream template Source. When evidence is missing the Routine records the reason in
the Goal's `status.md` and skips the proposal.

## Local development

Install [uv](https://docs.astral.sh/uv/), then create and activate a virtual environment
from the repository root.

```sh
./scripts/venv_setup.sh
source .venv/bin/activate
```

After making changes, check formatting, lint, and types:

```sh
./scripts/format.sh
./scripts/validate.sh
```

With PostgreSQL running, test Super Agent with evals:

```sh
python -m evals --tag smoke
```

## Learn more

- [Build your first agent](https://docs.agno.com/agent-platform/first-agent)
- [Run coding agents](https://docs.agno.com/agent-platform/coding-agents)
- [Organize work with CompanyOS](https://docs.agno.com/agent-platform/company-os)
- [Deploy to Render](https://docs.agno.com/agent-platform/deploy-render)
- [Scale the platform](https://docs.agno.com/agent-platform/scaling)
