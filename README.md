# AgentOS: The Agent Platform for Your Company

AgentOS gives your company one place to build, run, and manage its agents. Automate day-to-day work with custom agents and workflows, and build agents that serve your customers. AgentOS is open source, runs in your cloud, and gives you complete control of your data.

## What's included

- **Super Agent.** The agent your team talks to about the platform. Ask it to build an agent, run one you already have, create a Project, or give the right agent a Task.
- **CompanyOS.** Give your agents a Goal to work toward. For example, the included AgentOS maintenance Goal checks the upstream template every Monday. When it finds a newer Agno version, it proposes an upgrade Task for your team to review.
- **Custom agents, teams, and workflows** for your team and your customers. Create them in Studio, write them in Python, or ask Super Agent to build them for you. Try asking it to build Dot, an agent that turns what your team shares into notes and connects related ideas over time.
- **Coding agents.** Add Claude Code and Codex to your agent platform with `/setup-coding-agents`. Give them work in the AgentOS UI, through Super Agent, or from an MCP client.

Use the [AgentOS UI](https://os.agno.com) to chat with agents, inspect runs and traces, and track their work. This template runs locally with Docker and deploys to Render.

> [!TIP]
> Connect your Claude, ChatGPT, Claude Code or Codex to your AgentOS over MCP. Use your favorite MCP client to build and run swarms of agents.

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
3. Open **Super Agent** and choose "Help me set my first Goal. Ask me what I want to achieve."

## Deploy to Render

To deploy your AgentOS, follow the [Render deployment guide](https://docs.agno.com/agent-platform/deploy-render) or ask your coding agent to run [/deploy-platform](.agents/skills/deploy-platform/SKILL.md).

## Connect Slack

Follow the [Slack interface setup](https://docs.agno.com/agent-platform/connect-slack). Set `SLACK_BOT_TOKEN` and `SLACK_SIGNING_SECRET`. To receive proactive updates, also set `AGENTOS_PROACTIVE_CHANNEL`.

If you already have a Slack app, add `message.channels` and `message.groups` under **Event Subscriptions → Subscribe to bot events**. People can then reply without another mention in public and private channel threads Super Agent has joined.

When Slack is configured, Super Agent has tools to read channel history and threads, post messages, and reply in threads. These tools use the bot’s Slack access from Slack, the AgentOS UI, and MCP.

## Skills

This codebase comes with skills that teach your coding agent how to work on your platform, from setting it up to deploying it. Ask it to run the skill you need:

| When you want to | Run the skill |
| --- | --- |
| Set up the platform | [/setup-platform](.agents/skills/setup-platform/SKILL.md) |
| Turn on coding agents | [/setup-coding-agents](.agents/skills/setup-coding-agents/SKILL.md) |
| Build a new agent | [/create-agent](.agents/skills/create-agent/SKILL.md) |
| Write evals to test an agent | [/create-evals](.agents/skills/create-evals/SKILL.md) |
| Find out why an agent falls short and fix it | [/improve](.agents/skills/improve/SKILL.md) |
| Deploy to Render | [/deploy-platform](.agents/skills/deploy-platform/SKILL.md) |

## Local development

Install [uv](https://docs.astral.sh/uv/), then create and activate a virtual environment
from the repository root.

```sh
./scripts/setup_venv.sh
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

## Make this codebase yours

Create an empty private repository on GitHub and use the commands below to commit and
push your changes. Your new repository will start with one commit containing those files.

```sh
git remote rename origin upstream
git remote add origin https://github.com/YOUR-ORG/YOUR-REPO.git
git branch -m main template-main
git checkout --orphan main HEAD
# Use git add <path> for any new or modified files you want to include.
git commit -m "Initialize agent platform"
test "$(git rev-list --count main)" = 1 && git push -u origin main
```

## Learn more

- [Build your first agent](https://docs.agno.com/agent-platform/first-agent)
- [Run coding agents](docs/coding-agents.md)
- [Organize work with CompanyOS](https://docs.agno.com/agent-platform/company-os)
- [Deploy to Render](https://docs.agno.com/agent-platform/deploy-render)
- [Scale the platform](https://docs.agno.com/agent-platform/scaling)
