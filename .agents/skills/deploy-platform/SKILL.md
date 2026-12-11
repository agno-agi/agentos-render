---
name: deploy-platform
description: Deploy this AgentOS to Render through its Blueprint, configure the public URL for scheduling and MCP sign-in, and check the live platform. Use when the person wants the platform live or in production, wants to redeploy or update what is deployed, or wants a production setting or credential changed.
---

# Deploy the platform on Render

Your job is to get this repository running on Render with sign-in on, and to show that it
works. Render builds and runs whatever is pushed to the connected branch, from
[render.yaml](../../../render.yaml). The person clicks in the Render dashboard and enters the
secrets; you prepare the repository, tell them what to click and check each result.

You are done when the deployed platform runs with `RUNTIME_ENV=prd`, `/health` answers,
`/agents` refuses a request with no token, and the AgentOS UI connects and gets an answer
from Super Agent. Say which of these you checked yourself and which the person told you.

The order matters. A new deployment starts with no sign-in so that the AgentOS UI can
connect and issue the key, so do steps 3 and 4 straight after step 2.

## 1. The repository

Use the GitHub `OWNER/REPO` the person specified. If it’s unclear, ask “Which GitHub
`OWNER/REPO` should I use?” Wait for their answer before creating the repository or pushing.

Use a private repository unless they want it public. If `origin` points to the template, rename it to `upstream` and set
`origin` to their repository.

For the first push, confirm `git ls-remote origin` succeeds and returns no refs. Review
`git status` and commit the files the person wants to deploy. Keep `.env` and credentials
out of Git. Follow [Make this codebase yours](../../../README.md#make-this-codebase-yours)
to keep the original branch locally and create a fresh `main` with the same files.
Skip the branch rename if there is no local `main`. On a retry, reuse the initial
commit you already prepared. Verify `git rev-list --count main` returns `1`, then
run `git push -u origin main`.

If the remote already has commits, use its existing deployment branch and history.
Never force-push during deployment.

Before pushing, read [`app/sandbox.py`](../../../app/sandbox.py) and the `agents` list in
[`app/main.py`](../../../app/main.py). With a coding agent listed and `SANDBOX_ENABLED = True`,
the Blueprint's `SANDBOX_PROVIDER=agentcore` stops the API from starting until the AWS
settings in [docs/agentcore.md](../../../docs/agentcore.md) are
set in Render. Do that setup first, or deploy with sandboxes off and add them later with
[setup-coding-agents](../setup-coding-agents/SKILL.md).

The Blueprint creates a project named **agent-platform** with a **Production** environment. To use
another name, change `projects[0].name` in `render.yaml` before the first deploy.

## 2. The Blueprint

If the person already has this deployed, reuse its Blueprint, service and database and go to
"Updating" below. For a new one, in the [Render dashboard](https://dashboard.render.com):

1. **New > Blueprint**, connect the repository, choose the branch.
2. Enter `OPENAI_API_KEY`, and `dev` for `RUNTIME_ENV`. Render asks for these two only now.
3. Review what will be created and its cost, then **Deploy Blueprint**.
4. Wait for the API to be live and copy its public HTTPS URL.

It creates one always-on API instance (`1c-2g`: 1 CPU, 2 GB) and a PostgreSQL 18 database
that accepts private connections only, both in Virginia.

## 3. Sign-in

In [AgentOS](https://os.agno.com/?ref=render-template), the person creates a **Live**
connection with the Render URL, enables JWT authorization for it (when connecting, or later
from the OS Settings page) and copies the public verification key.

## 4. Production settings

In the Render service's **Environment**, the person sets:

| Variable | Value |
| --- | --- |
| `AGENTOS_URL` | The Render service’s public HTTPS URL without a trailing slash. The scheduler and MCP sign-in use this URL. |
| `JWT_VERIFICATION_KEY` | The whole public PEM, with real line breaks and no quotes around it. |
| `RUNTIME_ENV` | `prd`, in the same save as the key. With `prd` and no key the API refuses to start. |
| What the agents need | For example `ANTHROPIC_API_KEY` or `CLAUDE_1_OAUTH_TOKEN` for `claude-1`. [example.env](../../../example.env) lists them. |

Then **Save, rebuild, and deploy**. Secrets go into Render by the person's hand, never
through you. Leave settings that already work as they are.

To connect Claude or ChatGPT, add `<AGENTOS_URL>/mcp` in the client, sign in with Agno
and approve the connection. Use the same public origin registered in the AgentOS UI.
Coding clients can use `uvx agno connect --url <AGENTOS_URL>`. People who previously
connected with a shared secret will need to reconnect and sign in.

## 5. Check it

- `/health` answers and `/docs` loads.
- `/agents` with no token is refused.
- The AgentOS UI connects and Super Agent answers the person. New users get the `platform`
  role by default and can use Super Agent. Before onboarding external users, set
  `default_role` to `member` in [app/auth.py](../../../app/auth.py) and redeploy.
  Grant `platform` access as needed in the AgentOS UI or through the `/authz` API.
- With MCP set up: a POST to `/mcp` with no token is refused and the person's client
  connects. A plain `GET /mcp` shows nothing either way.

Production has its own database. Agents built by Super Agent locally, documents and CompanyOS
records are not there until they are added there.

## Updating

Push to the connected branch and watch the deploy; with auto-deploy off, **Manual Deploy >
Deploy latest commit**. Change settings in **Environment**. Keep changes to the service or
database in `render.yaml`, because the next Blueprint sync overwrites dashboard changes that
conflict with it; `RUNTIME_ENV` and `OPENAI_API_KEY` are the exception and keep their
dashboard values. Keep the database: every conversation, agent built in Studio and CompanyOS
record is in it.

To enable hosted coding agents, follow [setup-coding-agents](../setup-coding-agents/SKILL.md).

## Scale the API on Render

Create a Render Key Value instance in the same workspace and region as `agentos-api`
(Virginia in this Blueprint). Use its internal connection URL for `REDIS_URL` and complete
the [shared scaling setup](../../../docs/scaling.md#prepare-the-first-instance) with one API instance.
[Render Key Value guide](https://render.com/docs/key-value)

In [render.yaml](../../../render.yaml), change `numInstances` from `1` to `2` on the
`agentos-api` web service. Push to the connected branch and sync the Blueprint. Then run the
[cross-instance checks](../../../docs/scaling.md#add-the-second-instance).
[Render scaling reference](https://render.com/docs/blueprint-spec#scaling)
