# Run coding agents on AgentOS

Your platform includes two coding agents: **`claude-1`** (Claude Code) and **`codex-1`** (Codex).
Ask Super Agent to give one a piece of work, or talk to one directly. They explore code,
build features, run checks, and open pull requests once you configure GitHub access.

A coding agent works on any repository you name in your request. There is no repository
to set up. First enable an agent, then choose a sandbox for isolation and checkpoint recovery.

To have your own coding agent do the setup, ask it to run `/setup-coding-agents`.

## Enable a coding agent

An included agent is on when `app/main.py` imports its factory and calls it in the `agents`
list. For a public deployment, complete JWT setup before turning one on.

1. Give the coding agent a sign-in, in `.env` locally or your hosted environment settings.
   A plan or an API key both work. For a plan, set `CLAUDE_1_OAUTH_TOKEN` for `claude-1`, or
   `CODEX_1_AUTH_JSON` (or `CODEX_1_ACCESS_TOKEN` on ChatGPT Enterprise) for `codex-1`;
   [the section below](#sign-a-coding-agent-in-a-plan-or-an-api-key) shows how to make
   each one. For an API key, `claude-1` uses `ANTHROPIC_API_KEY` and `codex-1` uses
   `OPENAI_API_KEY`, which is already set. When both are set the plan is used, and the
   coding agent is never given the API key.
2. In [app/main.py](../app/main.py), import the agent's factory from `agents.coding_agents`
   and call it in the `agents` list. If those lines are there but commented out, uncomment
   them. Keep your other agents.
3. Locally, run `docker compose up -d`. On a host, run `./scripts/format.sh` (it needs the
   [local development](../README.md#local-development) environment), commit, push and deploy.
   Then open the agent in AgentOS.

Try:

> Explain what https://github.com/YOUR-ORG/YOUR-REPO does and suggest three improvements. Don't change any files.

Name the repository in the request. In a new sandbox there is no project until the coding
agent clones one.

[agents/coding_agents.py](../agents/coding_agents.py) defines their models and options.
On the API host, Codex keeps its own command sandbox (`workspace-write`). In a sandbox it runs
with `full-access`: the sandbox is the boundary, and Codex's own cannot start inside one.
To disable an agent, comment out its import and factory call and redeploy.

## Sign a coding agent in: a plan or an API key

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
codex_login_dir=$(mktemp -d) &&
  printf 'cli_auth_credentials_store = "file"\n' > "$codex_login_dir/config.toml" &&
  CODEX_HOME="$codex_login_dir" codex login &&
  jq -ce . "$codex_login_dir/auth.json" > "$codex_login_dir/sign-in.json"
```

Open `sign-in.json` from that temporary folder in your editor. Copy the single line into
`CODEX_1_AUTH_JSON` in your secret settings. In a local `.env`, wrap the value in single
quotes. After saving it, remove the temporary folder in the same terminal with
`rm -r -- "${codex_login_dir:?}"`. Use that sign-in only for this coding agent. Codex
refreshes its tokens as it works, and the platform keeps the current copy encrypted in
its database. If the agent needs a fresh sign-in, repeat these steps with a new folder.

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

- **`codex-1` on a ChatGPT sign-in does one piece of work at a time.** What a second request
  gets depends on how it is sent. A direct request, a Task and work Super Agent starts in the
  background wait their turn, for up to 30 minutes. A request over MCP, and one Super Agent
  passes on and waits for, is answered at once with "codex-1 is busy". `claude-1` is not limited.
- **More coding agents.** Add `create_claude_agent(2)` or `create_codex_agent(2)` in
  `app/main.py` for `claude-2` and `codex-2`. They read `CLAUDE_2_OAUTH_TOKEN` and
  `CODEX_2_AUTH_JSON`. Give each its own sign-in; never share one between two coding agents.

## Sandboxes and checkpoints

Without a sandbox, coding agents run directly on the API host with access to its
files, commands, and environment. Use that mode with trusted users.

A sandbox gives each conversation and each Task its own environment.
Checkpoints save its files and native coding session for recovery.
Choose **Docker for local development** or **AgentCore for a hosted platform**.

In [app/sandbox.py](../app/sandbox.py), enable sandboxes:

```python
SANDBOX_ENABLED = True
```

A new sandbox starts empty. The coding agent clones the repository, branch or pull request
the work names, with ordinary git. For private repositories and for pushing, configure
[GitHub access](#publish-changes-to-github).

Complete the backend setup below before deploying this change. Compose selects
`SANDBOX_PROVIDER=docker`; the deployed platform selects `agentcore`.
`RUNTIME_ENV` still controls JWT authorization independently.

### Local Docker sandbox

Configure `.env` using the [local setup instructions](../README.md#or-run-it-yourself).
The `/var/run/docker.sock` mount under `agentos-api.volumes` and the `agno-sandbox` entry in
`compose.yaml` must both be on; uncomment them if they are commented out. From the repository
root, start the platform:

```sh
docker compose up -d --build
./scripts/mcp_check.sh
```

The first command builds the API and, through the `agno-sandbox` entry, the Dockerfile's
`sandbox` stage as `agno-sandbox:local`. The API runs in Compose and starts separate
containers from that image for coding sessions. Run it again when dependencies or the
Dockerfile change, so the sandbox holds the same Agno as the API.

The enabled mount gives the API access to your Docker daemon through its socket. Use this for
trusted local development; coding sandboxes receive no socket. Checkpoints persist
in the project's `tmp/checkpoints` folder while those files remain. Comment the mount
out again when disabling Docker sandboxes and run `docker compose up -d agentos-api`.

Each coding agent's sign-in reaches its sandbox automatically: the plan credential when it has
one, otherwise the API key. For private repositories and publishing,
configure [GitHub access](#publish-changes-to-github).

### AWS AgentCore sandbox

Your API stays on its current host. AgentCore runs coding sessions, and S3 stores
their checkpoints. Run [scripts/aws.py](../scripts/aws.py) locally to set this up.
It creates the runtime, image repository, checkpoint bucket, and required IAM identities.

#### 1. Configure AWS

You need Docker with ARM64 build support and an AWS profile that can manage
CloudFormation, ECR, AgentCore, S3 and IAM. These provisioning
permissions stay on your computer; the hosted API uses separate credentials.
Prepare your Python environment. If this repository's `.venv` is already active,
skip these commands. If another environment is active, run `deactivate` first:

```sh
./scripts/setup_venv.sh
source .venv/bin/activate
```

Add your profile to the existing `.env` (copy [example.env](../example.env) if needed):

```dotenv
AWS_PROFILE=your-profile
AWS_REGION=us-east-1
```

For SSO, use [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
to configure the profile with `aws configure sso`, then sign in:

```sh
aws sso login --profile your-profile
```

Preview the account, region, and resource names:

```sh
scripts/aws.py plan
```

`plan` verifies your AWS identity without changing anything. Check the account and
region before continuing.

<details>
<summary>Optional setup settings</summary>

The script reads `.env`; exported variables take precedence. Omit `AWS_PROFILE` to
use default AWS credentials. Region precedence is `AWS_REGION`, `AWS_DEFAULT_REGION`,
profile region, then `us-east-1`.

| Variable | Default |
| --- | --- |
| `DEPLOYMENT_NAME` | `agentos-sandbox` |
| `BUCKET_NAME` | Derived from deployment name, account, and region. |
| `CHECKPOINT_PREFIX` | `agentos/checkpoints/` |

Keep credentials in your AWS profile and account-specific settings out of Git.

</details>

#### 2. Create the resources

```sh
scripts/aws.py apply
```

This creates two CloudFormation stacks, builds and uploads the ARM64 sandbox image,
and waits for the runtime and endpoint to be ready. It keeps the last five images and
removes older ones. Resources incur AWS charges.

A sandbox session ends after 15 idle minutes or four hours in all. The next turn starts a
new session and restores the last checkpoint. A coding agent may work on one request for up to
three hours.

Wait for **Sandbox resources are ready**, then keep the printed settings for the
next steps. To retrieve them again, run `scripts/aws.py status`.

#### 3. Create credentials for your API

Your local profile provisions resources. The script creates a separate
`ApplicationUser` with access to the runtime and checkpoint storage for your API.

In the AWS console:

1. Open **IAM → Users** and select the printed `ApplicationUser`.
2. Open **Security credentials → Create access key**.
3. Choose the use case for an application running outside AWS and save the key securely.

Use this application's key on your API host. Keep your provisioning credentials local.
If your API already uses an AWS workload role, grant it the application user's scoped
policy instead; the runtime's execution role is a separate identity.

#### 4. Connect and deploy

In your API host's environment settings, add:

| Variable | Value |
| --- | --- |
| `SANDBOX_PROVIDER` | `agentcore` |
| `AWS_ACCESS_KEY_ID` | The application user's access key ID. |
| `AWS_SECRET_ACCESS_KEY` | Its secret access key. |
| `AWS_REGION` | The region printed by the script. |
| `AGENTCORE_RUNTIME_ARN` | The printed runtime ARN. |
| `AGENTCORE_CHECKPOINT_BUCKET` | The printed checkpoint bucket. |
| `AGENTCORE_CHECKPOINT_PREFIX` | The printed checkpoint prefix. |

Keep production JWT authorization, database settings, and your agents' model keys and
plan credentials. Agno gives each coding agent's sandbox that coding agent's sign-in. For IAM user keys, remove stale
`AWS_PROFILE` or `AWS_SESSION_TOKEN` settings from the hosted API.

Confirm sandboxes are enabled in `app/sandbox.py`, and the
coding agents are enabled in `app/main.py`. Push any code changes to your deployment
branch, then save the environment settings and redeploy. No Docker daemon or persistent API
disk is needed on the host.

#### 5. Try a coding agent

Once the API is healthy, select your deployed platform in AgentOS and start a new
conversation with an enabled coding agent:

> Create sandbox-check.txt containing "AgentCore is working", then read it back.
> Do not commit or push anything.

Confirm the run completes and reads back the file.
Repeat for each enabled agent. If it fails, inspect the run error and API logs;
runtime startup errors are in CloudWatch. A healthy API alone does not prove execution.

<details>
<summary>Verify checkpoint recovery</summary>

After the test turn finishes and its checkpoint is saved, replace the API instance
and stop the test's AgentCore runtime session. Continue the **same conversation as
the same user** and ask it to read `sandbox-check.txt` without recreating it.
Verify the file and native coding session are restored.

Restarting only the API can reconnect to a live sandbox, so it does not prove recovery.
Checkpoints restore the last saved state, not unfinished edits or running processes,
and cannot undo external actions such as Git pushes.

Keep the bucket private, preserve active checkpoints, and use the same bucket/prefix
across this platform's API replicas.

</details>

<details>
<summary>Update or troubleshoot AWS resources</summary>

Run `scripts/aws.py apply` again after changing sandbox dependencies or the Dockerfile, and
after an upgrade of this template that changes how long a sandbox may live. Apply before you
deploy the upgraded API: the API must not ask for a longer life than the runtime allows.
Keep resource names and the checkpoint prefix stable. Updating the API alone does not
update the AgentCore image.

If provisioning fails, inspect the named stack's **Events** in CloudFormation before
retrying. The script rejects unrelated stacks and storage replacements. For runtime
access errors, compare the API's region, ARN, credentials, and bucket with
`scripts/aws.py status`.

</details>

<details>
<summary>Remove the AWS resources</summary>

Disable the coding agents and redeploy first. Delete the application's access keys
in IAM, then delete the `<DEPLOYMENT_NAME>-runtime` stack followed by
`<DEPLOYMENT_NAME>-foundation` in CloudFormation.

S3 checkpoints and ECR images are retained. Empty and delete them separately when no
longer needed; CloudWatch logs may also remain. Retained resources can incur charges.

</details>

## Publish changes to GitHub

Git and the GitHub CLI are included in both the API and sandbox images. Create a
[fine-grained personal access token](https://github.com/settings/personal-access-tokens/new):

1. Give it a name such as **AgentOS** and choose an expiration date.
2. Set **Resource owner** to the user or organization that owns the repository.
3. Under **Repository access**, choose **Only select repositories** and select the
   repositories your coding agents should work on. A coding agent reaches every repository
   the token reaches, so this choice is the limit on what it can work on.
4. Under **Repository permissions**, set **Contents** and **Pull requests** to
   **Read and write**. Leave other permissions at their defaults.
5. Generate the token. If the organization requires approval, have an owner approve
   it before using it for private access or publishing.
6. Copy it into `GH_TOKEN` in `.env` locally or your API host's environment settings.
   Keep it out of source code and agent prompts.

The token acts as your GitHub user and cannot grant access you don't already have.
If the agent must edit `.github/workflows`, also grant **Workflows: Read and write**.

The template forwards the token to coding sandboxes and configures Git to authenticate
through `gh`. The same token clones private repositories. No interactive GitHub login
is needed.

Super Agent uses `GH_TOKEN` with read-only GitHub tools. If your deployment only set
the old read token, rename that secret to `GH_TOKEN`. On a private repository,
reading CI results may need a classic token with `repo` or
a GitHub App; Super Agent says so when it could not read the checks.

Commits default to `AgentOS <agentos@localhost>`. To use your own identity, set
`GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, and `GIT_COMMITTER_EMAIL`.
These settings are also forwarded to sandboxes. For different repository credentials,
pass overrides through the provider's `env` argument.

Redeploy the API after changing environment settings and start a new coding conversation.
When upgrading an older sandbox image, rebuild it locally or run `scripts/aws.py apply`
for AgentCore once. Later token changes do not require rebuilding the image.

Try:

> In YOUR-ORG/YOUR-REPO, make a small improvement on a new branch, run the relevant
> checks, and open a pull request. Do not merge it.

Review the PR before scheduling improvement work. Without a sandbox, the deployed API
image has no `.git` directory; ask the agent to clone the repository into a separate
writable directory first. In a sandbox the coding agent clones what it needs.

## Hand work over from your own Claude

Every agent on the platform is reachable over MCP at `/mcp`, so a person can hand work to a
coding agent from the Claude or ChatGPT they already use. One command adds the platform to
the coding clients on your computer (Claude Code, Claude Desktop, Codex, Cursor):

```sh
uvx agno connect --url http://localhost:8000
```

For a deployed platform, the [deploy-platform](../.agents/skills/deploy-platform/SKILL.md)
skill sets up sign-in for MCP, and the same command takes `--url <AGENTOS_URL>`.

- **A quick task, a few minutes at most: ask the coding agent directly.** The call waits for
  the whole job and returns the answer.
- **A long task: ask Super Agent to hand it over.** "Hand this to Codex 1 in the background and
  do not wait for it; I will ask for the result later." Super Agent answers in seconds. The
  work runs on the platform, and the result is there when you ask for it, in the same
  conversation or a new one. Nothing is sent to you unasked.
- **A call that is cut short does not lose the work.** If your client times out or you stop a
  direct call, the run goes on and is saved. Find it with `get_sessions` and `get_session_runs`.
- **Super Agent may be waiting for a yes.** When it needs a confirmation, its answer opens by
  saying the run is paused and what it is waiting for. Confirm with `continue_run`.
- **A busy `codex-1` says so at once over MCP.** Ask again later, or hand the work over through
  Super Agent, which waits its turn.

## Work on any repository

Name the repository in your request, and the branch or pull request when there is one:

> In YOUR-ORG/website, fix the broken link on the pricing page and open a draft pull request.

The coding agent clones it in its sandbox and works there. Each conversation and each Task
has its own sandbox; share work through Git commits and pull requests.

To have repositories cloned and ready in every new sandbox, list them in
[app/sandbox.py](../app/sandbox.py):

```python
REPOSITORIES = [Repository("https://github.com/YOUR-ORG/YOUR-REPO", branch="main")]
```

The list saves the coding agent a step. It does not limit what the coding agent may clone:
the GitHub token does, so scope the token to the repositories you mean.

## Get a pull request to merge-ready

With both coding agents enabled and running in [sandboxes](#sandboxes-and-checkpoints),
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

## Scaling

When you need multiple API instances, follow the [scaling guide](scaling.md) for
Redis and coordination across replicas.
