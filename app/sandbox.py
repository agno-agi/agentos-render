"""Optional Docker and AgentCore sandboxes."""

import re
from collections.abc import Mapping
from os import getenv
from pathlib import Path

from agno.sandbox import Repository, Sandbox
from agno.sandbox.checkpoint import FileCheckpointStore
from agno.sandbox.docker import DockerSandbox

SANDBOX_ENABLED = False
# Optional: more repositories to have cloned and ready in every new sandbox, for example
# Repository("https://github.com/YOUR-ORG/YOUR-REPO", branch="main"). A coding agent clones
# any other repository the work names, so this list is a convenience, not a limit.
REPOSITORIES: list[Repository] = []
PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_CHECKPOINTS = PROJECT_ROOT / "tmp" / "checkpoints"


def platform_repository() -> Repository | None:
    """This platform's own repository and branch, worked out with no setup.

    Render names them for a service it deploys from GitHub. A local checkout names them in its
    .git folder. None when neither does, or when the repository is not on GitHub.
    """
    slug, branch = getenv("RENDER_GIT_REPO_SLUG"), getenv("RENDER_GIT_BRANCH")
    if not slug or not branch:
        try:
            config = (PROJECT_ROOT / ".git" / "config").read_text()
            head = (PROJECT_ROOT / ".git" / "HEAD").read_text().strip()
        except OSError:
            return None
        origin = re.search(r'\[remote "origin"\][^\[]*?^\s*url\s*=\s*(\S+)', config, re.MULTILINE | re.DOTALL)
        found = (
            re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([^/\s]+/[^/\s]+?)(?:\.git)?/?", origin[1])
            if origin
            else None
        )
        if found is None or not head.startswith("ref: refs/heads/"):
            return None
        slug, branch = found[1], head.removeprefix("ref: refs/heads/")
    try:
        return Repository(f"https://github.com/{slug}", branch=branch)
    except ValueError:
        return None


def ready_repositories() -> list[Repository]:
    """The repositories cloned and ready in every new sandbox: this platform's own, then REPOSITORIES."""
    own = platform_repository()
    listed = [item for item in REPOSITORIES if own is None or item.url.lower() != own.url.lower()]
    return ([own] if own is not None else []) + listed


def sandbox_provider() -> Sandbox | None:
    """Use the selected backend only when sandboxes are enabled in code."""
    if not SANDBOX_ENABLED:
        return None

    provider = getenv("SANDBOX_PROVIDER", "docker")
    if provider == "docker":
        return docker_sandbox()
    if provider == "agentcore":
        runtime_arn = getenv("AGENTCORE_RUNTIME_ARN", "").strip()
        checkpoint_bucket = getenv("AGENTCORE_CHECKPOINT_BUCKET", "").strip()
        if not runtime_arn or not checkpoint_bucket:
            raise ValueError("AgentCore requires AGENTCORE_RUNTIME_ARN and AGENTCORE_CHECKPOINT_BUCKET.")
        return agentcore_sandbox(
            runtime_arn=runtime_arn,
            checkpoint_bucket=checkpoint_bucket,
            checkpoint_prefix=getenv("AGENTCORE_CHECKPOINT_PREFIX", "agentos/checkpoints/"),
        )
    raise ValueError("SANDBOX_PROVIDER must be 'docker' or 'agentcore'.")


def docker_sandbox(env: Mapping[str, str] | None = None) -> DockerSandbox:
    return DockerSandbox(
        image="agno-sandbox:local",
        network="isolated",
        workspace_mb=2048,
        checkpoints=FileCheckpointStore(LOCAL_CHECKPOINTS),
        env=sandbox_env(env),
    )


def agentcore_sandbox(
    runtime_arn: str,
    checkpoint_bucket: str,
    checkpoint_prefix: str = "agentos/checkpoints/",
    env: Mapping[str, str] | None = None,
) -> Sandbox:
    from agno.sandbox.agentcore import AgentCoreSandbox
    from agno.sandbox.s3 import S3CheckpointStore

    return AgentCoreSandbox(
        runtime_arn=runtime_arn,
        checkpoints=S3CheckpointStore(
            bucket=checkpoint_bucket,
            prefix=checkpoint_prefix,
            region=getenv("AWS_REGION") or getenv("AWS_DEFAULT_REGION"),
        ),
        env=sandbox_env(env),
    )


def sandbox_env(overrides: Mapping[str, str] | None = None) -> dict[str, str]:
    """Pass GitHub access and commit identity to coding sessions."""
    names = (
        "GH_TOKEN",
        "GITHUB_READ_TOKEN",
        "GIT_AUTHOR_NAME",
        "GIT_AUTHOR_EMAIL",
        "GIT_COMMITTER_NAME",
        "GIT_COMMITTER_EMAIL",
    )
    values = {name: value for name in names if (value := getenv(name))}
    values.update(overrides or {})

    # Either name is enough: git and gh in the sandbox read GH_TOKEN.
    if values.get("GITHUB_READ_TOKEN") and not values.get("GH_TOKEN"):
        values["GH_TOKEN"] = values["GITHUB_READ_TOKEN"]
    return values
