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

Follow the [Slack interface setup](https://docs.agno.com/agent-platform/connect-slack). Set `SLACK_BOT_TOKEN`, `SLACK_SIGNING_SECRET` and `AGENTOS_PROACTIVE_CHANNEL`.

## Skills

This codebase comes with skills that teach your coding agent how to work on your platform, from setting it up to deploying it. Ask it to run the skill you need:

| When you want to | Run the skill |
| --- | --- |
| Set up the platform | [/setup-platform](.agents/skills/setup-platform/SKILL.md) |
| Turn on coding agents | [/setup-coding-agents](.agents/skills/setup-coding-agents/SKILL.md) |
| Build a new agent | [/create-agent](.agents/skills/create-agent/SKILL.md) |
| Change an agent: new tools, new behavior or a bug fix | [/extend-agent](.agents/skills/extend-agent/SKILL.md) |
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

Create an empty private repository on GitHub. In your local clone, run `git status`
and commit the files you want to deploy, including any new agents. Keep `.env` and
credentials out of the commit.

If `origin` still points to the template, connect your repository.

```sh
git remote rename origin upstream
git remote add origin https://github.com/YOUR-ORG/YOUR-REPO.git
```

Run `git ls-remote origin`. Continue only if it succeeds and prints nothing.
For a repository that already has commits, use its existing branch and history.

For the first push, keep the original local `main` branch as `template-main`
and start a fresh `main` from the files in your current commit. Check that
`git diff --cached --name-only` is empty. Skip the rename if you have no local
branch named `main`. If you already created the initial commit, go straight to the push.

```sh
git branch -m main template-main
git checkout --orphan main HEAD
git commit -m "Initialize agent platform"
```

Check that `git rev-list --count main` prints `1`, then publish.

```sh
git push -u origin main
```

Keep working on `main`. Future commits go to your repository with a normal `git push`.

## Learn more

- [Build your first agent](https://docs.agno.com/agent-platform/first-agent)
- [Run coding agents](docs/coding-agents.md)
- [Organize work with CompanyOS](https://docs.agno.com/agent-platform/company-os)
- [Deploy to Render](https://docs.agno.com/agent-platform/deploy-render)
- [Scale the platform](https://docs.agno.com/agent-platform/scaling)
