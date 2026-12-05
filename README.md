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

The template seeds Routine instructions once. In **Company → AgentOS maintenance → agentos-maintenance**,
edit **Instructions**. Replace the paragraph that compares the installed and upstream versions
with the text below. Keep your other instructions and Routine settings, then save.

```text
Read this repository's pyproject.toml from the local repository Source to find the installed
Agno version. Read the target version from the upstream pyproject.toml Source. If the
target is equal to or older than the installed version, propose nothing. If it is newer,
submit one Task against the upstream pyproject.toml Source with
proposal_key="upgrade-agno-<target-version>" (for example, "upgrade-agno-3.3.2").
Use only the target version in that key, regardless of the date, installed version,
Task title or evidence hash.
```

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
- [Connect Slack](https://docs.agno.com/agent-platform/connect-slack)
- [Deploy to Render](https://docs.agno.com/agent-platform/deploy-render)
- [Scale the platform](https://docs.agno.com/agent-platform/scaling)