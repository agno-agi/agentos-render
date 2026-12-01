# AgentOS: an agent platform for your team, on your own cloud

AgentOS is an open-source agent platform that runs on your own cloud. You talk to one
agent, **Super Agent**. It runs the others: the agents, teams and workflows you build,
and Claude Code and Codex working as coding agents on your repositories. Ask it for an
answer, for a new agent, or for a piece of work that it tracks until a person has
reviewed it.

This repository is the server's configuration: which agents it serves, what Super Agent
can use, where it stores its data and how it is deployed. To change your platform, change
this repository, review the change and deploy it.

Built with [Agno](https://github.com/agno-agi/agno), it gives you:

- **Super Agent**, the one agent your team talks to: in the AgentOS UI, in Slack or
  through MCP.
- **Agents, teams and workflows** you build in Python, in Studio or by asking Super Agent.
- **Coding agents**: Claude 1 (Claude Code) and Codex 1 (Codex), switched on in
  `app/main.py`.
- **Company**: Goals, Projects, Tasks and scheduled Routines, so work is on record and a
  person reviews it.
- **Your own database and roles**: conversations, memory and knowledge stay in your
  PostgreSQL, and roles decide who can do what.
- **An API and MCP server** to use your agents from your products, Claude and ChatGPT.

The platform does not update itself. A weekly Routine checks whether this template has
moved to a newer Agno and proposes the upgrade as a Task. A coding agent can then prepare the
change for you to review, merge and deploy.

Use the [AgentOS UI](https://os.agno.com) to chat with agents, inspect runs and traces,
and track their work. This template runs locally with Docker and deploys to Render.

## Get started

Give this prompt to Claude Code, Codex or another coding agent on your computer:

```text
Help me set up my agent platform and build my first agent.

Clone https://github.com/agno-agi/agentos-render into a folder called agent-platform,
cd into it, and follow .agents/skills/setup-platform/SKILL.md.
```

It checks Docker, helps you configure your API key, starts the platform and gets Super
Agent answering. Your first agent is then one request to Super Agent. If you've already
cloned the repo, ask it to run `/setup-platform`.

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

## Put Super Agent to work

Super Agent is where every request starts. Give it a concrete one:

> Build an agent that turns meeting notes into decisions and action items, then run it on these notes: …

Super Agent runs an agent you already have or builds one for the job. Agents it builds
appear in the Agents list and are available through the API and MCP.

For work that takes more than one answer, ask it for a Project:

> Propose a Project to build a customer support agent. Break it into Tasks for my review.

The **Company** page keeps track of Goals, Projects, Tasks, and scheduled Routines.
You can approve work, assign it, review results, and request changes there or through
Super Agent. A Goal is a standing aim with no end date; a Project is an outcome that
finishes; a Task is one piece of work for one agent; a Routine runs on a schedule and
proposes work.

This template includes a weekly maintenance Routine. It compares the Agno version this
repository pins with the one the template pins and, when the template's is newer,
proposes one Task: "Upgrade to Agno X". It proposes nothing else and accepts nothing. To see the
proposal, ask Super Agent "What needs a decision?" or open the Company page.

### Super Agent reads GitHub

Set `GITHUB_READ_TOKEN` (or `GH_TOKEN`) and Super Agent can read GitHub itself: a pull
request, its diff and checks, files, issues and code search. Ask it:

> What does https://github.com/YOUR-ORG/YOUR-REPO/pull/123 change, and is it safe to merge?

It is given functions that read only: it cannot push, comment or open anything. It reads
whatever the token can read, for every person who can chat with it, so scope the token to
the repositories you mean. A fine-grained token with **Contents**, **Pull requests** and
**Commit statuses** set to **Read-only** is recommended; add **Issues** for it to read
issues. On a private repository, reading CI results may need a classic token with `repo`
or a GitHub App; Super Agent says so when it could not read the checks. Without a token
the platform starts as before and Super Agent says it has no GitHub access.

## Skills

This repository includes skills for changing it. Ask the coding agent on your computer
to follow the one that fits:

| Task | Skill |
| --- | --- |
| Build an agent | [/create-agent](.agents/skills/create-agent/SKILL.md) |
| Add tools, change behavior, or fix a bug | [/extend-agent](.agents/skills/extend-agent/SKILL.md) |
| Write evals | [/create-evals](.agents/skills/create-evals/SKILL.md) |
| Find weaknesses and improve reliability | [/improve](.agents/skills/improve/SKILL.md) |
| Review the repository before release | [/review-and-improve](.agents/skills/review-and-improve/SKILL.md) |

## Coding agents

The platform has two coding agents: **Claude 1** (`claude-1`, Claude Code) and **Codex 1**
(`codex-1`, Codex). Ask Super Agent to give one a piece of work, or talk to one directly
in AgentOS.

Each is on when its factory is in the `agents` list in `app/main.py`. The
[coding agents guide](docs/coding-agents.md) covers turning them on, their sign-ins and
sandboxes.

Once enabled, ask Super Agent:

> Ask codex-1 to review this project and suggest improvements. Don't change any files yet.

Without a sandbox, coding agents run on the API host with its file and credential access.
[Sandboxes](docs/coding-agents.md#sandboxes-and-checkpoints) provide isolated execution
and checkpoint recovery.

The maintenance Routine's upgrade Task changes this repository, so it needs a coding
agent. Accept the proposal in chat and Super Agent suggests one. With no coding agent
on, bring the upgrade in yourself with `git pull upstream main`.

### Get a pull request to merge-ready

With both coding agents enabled and running in [sandboxes](docs/coding-agents.md#sandboxes-and-checkpoints),
the platform has a workflow, **PR to merge-ready**. Ask Super Agent:

> Get this PR to merge-ready: https://github.com/YOUR-ORG/YOUR-REPO/pull/123

It runs in the background and Super Agent reports when it is done. Each round, `claude-1`
and `codex-1` review the pull request at the same time without seeing each other's
review. A triage agent keeps only the real problems a user would hit and drops nitpicks.
If nothing is kept, the pull request is merge-ready. Otherwise `claude-1` fixes the kept
points in its sandbox and the next round reviews the result. It stops after three rounds.

The report gives the result first, then what triage kept and dropped in each round and
why, the fix as a diff, and both reviews in full. The coding agents are told never to push or
comment, so the fix stays in the sandbox: apply the diff to the branch yourself. It works
on a pull request of any repository the GitHub token reaches. The steps are
in `workflows/merge_ready.py`; change them there.

### Sign a coding agent in: a plan or an API key

Each coding agent is one worker with one sign-in of its own. Both ways are supported:

- **A plan you already pay for.** `claude-1` runs on a Claude plan with
  `CLAUDE_1_OAUTH_TOKEN`. `codex-1` runs on a ChatGPT plan with `CODEX_1_AUTH_JSON`, or
  with `CODEX_1_ACCESS_TOKEN` on ChatGPT Enterprise. The work is billed to that plan.
- **An API key.** With no plan sign-in, `claude-1` uses `ANTHROPIC_API_KEY` and `codex-1`
  uses `OPENAI_API_KEY`, the key the platform already has. The work is billed at API
  prices.

Which one a coding agent uses:

| What is set | What it uses |
| --- | --- |
| A plan sign-in and an API key | The plan. The coding agent is never given the API key, on the API host or in a sandbox. Your other agents still use the key. |
| An API key and no plan sign-in | The API key. For `codex-1` this is every time you give it no plan sign-in, because `OPENAI_API_KEY` is always set. |
| Neither (`claude-1` only) | Nothing: it has no way to sign in and its run fails. |
| A plan sign-in that is empty, expired or refused | Nothing: its run fails and says so. It does not switch to the API key. |

Set these in `.env` locally and run `docker compose up -d`, or set them in your API
host's environment settings and redeploy. `docker compose restart` does not read `.env`
again.

**`claude-1`: `CLAUDE_1_OAUTH_TOKEN`.** On a computer with a browser and Claude Code
installed, run:

```sh
claude setup-token
```

Approve it in the browser with the account whose Claude plan the coding agent should use, and
paste the code the browser shows back into the terminal. The terminal then prints the
OAuth token, which starts with `sk-ant-oat01-`. Copy that into `CLAUDE_1_OAUTH_TOKEN`; the
coding agent passes it to Claude Code as `CLAUDE_CODE_OAUTH_TOKEN`. The OAuth token lasts one
year and Claude Code does not save it anywhere, so keep it in your secret store.

**`codex-1`: `CODEX_1_AUTH_JSON`.** This is the ChatGPT sign-in (`auth.json`), the way to
put Codex on a ChatGPT plan today. On a computer with a browser and the Codex CLI
installed, make a sign-in that only this coding agent will use, in a folder of its own,
so it is not the sign-in on your laptop:

```sh
mkdir -p ~/.codex-1
printf 'cli_auth_credentials_store = "file"\n' > ~/.codex-1/config.toml
CODEX_HOME=~/.codex-1 codex login
```

Sign in with the account whose ChatGPT plan the coding agent should use. Put the contents of
`~/.codex-1/auth.json` into `CODEX_1_AUTH_JSON`, on one line. In `.env`, wrap it in
single quotes. Then delete `~/.codex-1`, and do not use that sign-in anywhere else:
Codex replaces the tokens in it as it works, and the copy that is left behind stops
working. The platform keeps the current copy, encrypted, in its database, so the setting
only has to be right once. If `codex-1` ever fails to sign in, make a new sign-in the
same way and replace the setting.

**`codex-1` on ChatGPT Enterprise: `CODEX_1_ACCESS_TOKEN`.** A ChatGPT Enterprise
workspace can issue Codex access tokens. If yours does, use one instead of the sign-in:
on the workspace's **Access tokens** page, create a token with the **Codex** scope and an
expiry, and put it in `CODEX_1_ACCESS_TOKEN`. The coding agent passes it to Codex as
`CODEX_ACCESS_TOKEN`. Codex does not replace this token as it works, so nothing is stored
and `codex-1` is not limited to one piece of work at a time. When it expires, create a
new one and replace the setting. Set `CODEX_1_AUTH_JSON` or `CODEX_1_ACCESS_TOKEN`, not
both: with both set AgentOS does not start. This path has not been run
against a real Enterprise workspace.

Treat these values like passwords. Never commit them or paste them into a chat.

Two more things to know:

- **`codex-1` on a ChatGPT sign-in does one piece of work at a time.** A second Task or queued run
  waits for the first to finish. A direct request while it is working is answered with
  "codex-1 is busy". `claude-1` is not limited.
- **More coding agents.** Add `create_claude_agent(2)` or `create_codex_agent(2)` in
  `app/main.py` for `claude-2` and `codex-2`. They read `CLAUDE_2_OAUTH_TOKEN` and
  `CODEX_2_AUTH_JSON`. Give each its own sign-in; never share one between two coding agents.

## Make this platform yours

This repository is your platform's configuration, so keep it in a repository of your
own. Create an empty private GitHub repository, then point this checkout at it:

```sh
git remote rename origin upstream
git remote add origin https://github.com/YOUR-ORG/YOUR-REPO.git
git push -u origin HEAD
```

Your work now goes to your repository; `upstream` keeps the template available for
updates.

Coding agents push with `GH_TOKEN`. Every coding agent run uses this one token, so a push carries
the token's rights, not the rights of the person who asked. A coding agent works on any
repository you name, and reaches every repository the token reaches. Use a
[fine-grained token](docs/coding-agents.md#publish-changes-to-github) limited to the
repositories you mean, that can push branches and open pull requests, with no admin rights,
and protect `main` so nothing lands without a review.

## Deploy to Render

Ask the coding agent on your computer to follow
[/deploy-platform](.agents/skills/deploy-platform/SKILL.md), or:

1. Push your repository to GitHub. In Render, choose **New → Blueprint**, connect
   the repository, and select your branch and [render.yaml](render.yaml). With a coding
   agent on and `SANDBOX_ENABLED = True` in `app/sandbox.py`, set up the
   [AgentCore sandbox](docs/coding-agents.md#aws-agentcore-sandbox) first: the API does
   not start on Render without its settings.
2. Enter `OPENAI_API_KEY` and set `RUNTIME_ENV=dev` for initial setup. The Blueprint
   creates an API service and PostgreSQL database. Review the resources and deploy.
3. Connect the service's HTTPS URL as a **Live** connection at
   [os.agno.com](https://os.agno.com). In **Settings → OS Security**, enable JWT
   authorization and copy the public verification key.
4. Set these values in the Render service's **Environment**, then save and deploy:

   | Variable | Value |
   | --- | --- |
   | `AGENTOS_URL` | Your public HTTPS URL, without a trailing slash. |
   | `JWT_VERIFICATION_KEY` | The full public PEM, with real line breaks. |
   | `RUNTIME_ENV` | `prd`, set together with the verification key. |

Initial setup is unauthenticated; complete the authorization step before using the
platform in production. Verify that the UI connects and `/agents` rejects requests
without a token. Keep `RUNTIME_ENV=prd` on subsequent deployments.

With sign-in on, each new person starts with the `member` role, which can see and run
your agents, teams and workflows. Only the `platform` role can run Super Agent, use
Company and build components, so give it to the people who should have it, in the
AgentOS UI's user management or through the `/authz` API. Slack follows the same roles:
a sender without the `platform` role gets a private reply and no answer from Super Agent.

Add any other credentials your agents need directly in Render. Production has its
own database, so add their documents there too. See [example.env](example.env) for
the other settings, including the two that turn Slack on, and [scaling](docs/scaling.md)
before adding API replicas.

## Connect Claude, ChatGPT and other clients

Super Agent and your agents are also reachable over MCP. For Claude and ChatGPT, set
`MCP_CONNECT_SECRET` to a random secret in Render and redeploy. Connect the client to
`https://YOUR-DOMAIN/mcp` and enter the secret on the consent page.

For Claude Code, Codex and Cursor on your computer:

```sh
uvx agno connect --url https://YOUR-DOMAIN
```

## Local development

Install [uv](https://docs.astral.sh/uv/), then create and activate a virtual environment
from the repository root. If another environment is active, run `deactivate` first.

```sh
./scripts/venv_setup.sh
source .venv/bin/activate
```

The setup script installs the platform's dependencies and the development tools into `.venv`.
After making changes, format your code and check formatting, lint, and types:

```sh
./scripts/format.sh
./scripts/validate.sh
```

With PostgreSQL running, test Super Agent with the smoke evals. These spend model
calls and save results in the database:

```sh
python -m evals --tag smoke
```

Add cases in [evals/cases.py](evals/cases.py). Use `./scripts/mcp_check.sh` to check
the running MCP server without a model call.

See [AGENTS.md](AGENTS.md) for development conventions and
[Agno documentation](https://docs.agno.com) for framework guides.
