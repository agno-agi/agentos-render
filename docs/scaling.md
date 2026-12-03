# Scaling

## Start with one instance

The template runs one API instance that is always on, with one worker and PostgreSQL. That is
enough for most teams. It needs no Redis and no attached disk.

Without a sandbox, a coding agent's working files live in the API container and are lost when
the container is replaced. [Sandboxes with checkpoints](coding-agents.md#sandboxes-and-checkpoints)
keep that work.

## What changes with more than one instance

A request can reach one instance while another one does the work. The instances then need a
way to share what is happening.

| Piece | What it does | When you need it |
| --- | --- | --- |
| PostgreSQL | Holds conversations, CompanyOS records, schedules and the queue of work. | Always. Every instance already shares it. |
| Redis | Lets instances share live run events and requests to stop a run. | With more than one instance. |
| AgentCore and S3 | Run coding agents outside the API and keep their checkpoints. | With coding agents. |

Sticky sessions do not replace Redis. A request can reach instance A while a queue worker on
instance B runs it, and only Redis lets A stream B's events or stop its run.

## Before you add a second instance

1. **Coding agents.** Set up [AgentCore and S3](coding-agents.md#aws-agentcore-sandbox). Every
   instance must use the same runtime, checkpoint bucket and prefix. Skip this if you run no
   coding agents.
2. **Redis.** Add `redis` to the dependencies in `pyproject.toml` and run
   `./scripts/generate_requirements.sh`. Then give the queue a private Redis that every
   instance can reach, in [app/main.py](../app/main.py):

   ```python
   queue=QueueConfig(durable=True, db=db, redis=getenv("REDIS_URL")),
   ```

   The queue itself stays in PostgreSQL.
3. **One scheduler credential.** The scheduler calls the API with a credential that Agno
   makes when an instance starts. With several instances each one makes its own, and a
   scheduled call that reaches another instance is refused. Set one for all of them by
   passing `internal_service_token` to `AgentOS` in `app/main.py`, read from a setting you
   add to your host.
4. **The same sign-in settings.** `JWT_VERIFICATION_KEY` and `MCP_CONNECT_SECRET` must be the
   same on every instance. On most hosts they are, because instances share one service's
   environment.
5. **MCP clients.** Current clients send each request on its own, so any instance can answer.
   Older clients keep a session open and must reach the same instance every time. Either
   turn on sticky sessions for them, or set `stateless=True` on `MCPConfig` in
   [app/interfaces.py](../app/interfaces.py). Stateless mode turns off what needs a session:
   requests from the server to the client, and picking up a dropped stream.
6. **Add the instance.** Raise the number of instances in your host's settings. Keep
   instances always on, because the scheduler and the queue workers run inside them. Each
   instance opens its own database connections, so check your database plan allows them.

## What recovery covers

- **The queue in PostgreSQL.** Work that was waiting in the queue when an instance stopped is
  picked up again. Work that was already running may end with a message that the server
  stopped or restarted: ask for it again. A run that is tried again can repeat an action outside the platform, such
  as sending a message twice.
- **Checkpoints in S3.** A coding agent's files and its coding session come back from the last
  checkpoint. Running processes and unsaved changes do not, and a checkpoint cannot undo a
  push to GitHub.

## Test before you rely on it

Test through the public address, so requests reach different instances:

- Start a run, stream it, reconnect to it and stop it.
- Continue a saved conversation.
- Check that sign-in, roles, MCP clients and scheduled work behave the same.
- Replace an API instance and a sandbox, and check that queued work and checkpoints come back.
- Check that files agents create, and files people upload, still reach them. S3 checkpoints
  are not file hosting.

The template does not set any of this up for you.
