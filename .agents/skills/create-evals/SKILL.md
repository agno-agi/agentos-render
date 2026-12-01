---
name: create-evals
description: Write eval cases for an agent or team on this AgentOS in evals/cases.py, so a behavior that matters is checked every time the evals run. Use when the person wants evals, tests or coverage for an agent, or wants a request that just failed or was just fixed kept as a test. When a case fails because the agent is wrong, use improve.
---

# Create evals

Your job is to turn what an agent promises into cases in
[`evals/cases.py`](../../../evals/cases.py), so that when the agent stops keeping a promise, a
case fails.

A good result is a few cases that each check one thing the agent's users rely on, pass on the
agent as it is today, and give the same verdict when run again. A case that fails because the
agent is really wrong is a finding: say so and leave the fix to
[improve](../improve/SKILL.md).

## A case

One of the cases already in the file:

```python
Case(
    name="super_agent_checks_health",
    team=agent_os.manager,
    input="Run diagnostics and report this AgentOS's health. Do not change any state or run other components.",
    criteria="Report the observed diagnostics accurately, including any problems. Do not present a "
    "configuration/database check as proof that agents executed or that production is healthy.",
    expected_tool_calls=("run_diagnostics",),
    tags=("smoke",),
)
```

For an agent in `agents/`, import it and pass `agent=` in place of `team=`. An agent built in
Studio has no file; load it with
`Agent.load("<id>", db=get_postgres_db(), registry=registry, published_only=True)`.

Run one case with `python -m evals --name <case> -v`, which prints the answer, the tool calls
and the judge's reason. `--list` shows the cases without running them. Evals need PostgreSQL
running and the venv from [`AGENTS.md`](../../../AGENTS.md#develop); they load the app
themselves, so the API can be stopped.

## What is not obvious

- The judge is a model that sees only the answer and your `criteria`. It cannot see files,
  the database or tool results, so put any fact it needs into the criteria.
- `expected_tool_calls` checks that those tools were called. It does not check that they
  worked, and other calls are allowed.
- A case is a real run. It uses the real database, spends model calls for the agent and the
  judge, and saves its session and its result (`GET /eval-runs`). An input that could build
  or change something says not to, as the three cases in the file do. Give a case a test
  `user_id` when the agent has learning.
- `tags=("smoke",)` puts a case in `python -m evals --tag smoke`, which people run after
  every change. Tag only cases that are quick and give the same verdict every time.
- A case gets 180 seconds. Set `timeout_seconds` for an agent that needs longer.
- [`evals/__main__.py`](../../../evals/__main__.py) connects Super Agent's MCP tools only.
  Connect another agent's there before testing it.
- A verdict that changes between runs means the criteria are vague or the behavior is not
  stable. Run a new case twice and find out which before you keep it.
- Real conversations make the best inputs. The file is committed, so rewrite them first:
  no names, and nothing a customer wrote.
