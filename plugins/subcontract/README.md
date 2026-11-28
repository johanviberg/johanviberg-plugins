# subcontract

**Your best model is the general contractor. Let it plan, decide, and check the work, and subcontract the trades.**

![A synthetic subcontract session: the main session plans, and subagents on Haiku, Sonnet, and Opus find the code, implement, run the tests, and review](../../docs/subcontract/demo.gif)

<sub>A synthetic session in an invented invoicing app. The files, findings, and token counts are made up to show the flow; they are not a benchmark. [Replay it](../../docs/subcontract/demo.cast) with `asciinema play docs/subcontract/demo.cast` from the repository root.</sub>

## Why

Run a long coding session on your largest model and look at where the tokens go. Little of it is the thinking you chose that model for. Most of it is:

- test logs, read in full to find one failing assertion,
- files opened to find out where something lives,
- routine code written from a plan that was already settled,
- the same history re-sent on every turn, growing with all of the above.

All of it runs on the most expensive model you have, and all of it stays in the main session's context, so every later turn costs more and runs slower. You hit your quota sooner, and the session gets sluggish long before the work is done.

subcontract hands each kind of work to an agent pinned to the cheapest model that does it well. The agent does the reading in its own context and sends back a short report: the failing assertion, not the log; `path:line`, not the file. The main session stays small and keeps its model for what needs it.

## How it works

```
                     ┌──────────────────────────────┐
  you ─────────────▶ │  main session (any model)    │  plans · decides · reads reports
                     └──────────────┬───────────────┘
            ┌───────────────┬───────┴───────┬────────────────┐
            ▼               ▼               ▼                ▼
       explorer        implementer     test-runner       reviewer
        Haiku            Sonnet           Haiku           Sonnet
     where is X?     routine code     run the checks   find the bugs
                          │                                  │
              high-risk ──┤                     high-risk ───┤
                          ▼                                  ▼
                 careful-implementer             adversarial-reviewer
                        Opus                     Opus (+ Codex, opt-in)
```

What counts as high-risk is up to each project. A short **Agent routing** section in its `CLAUDE.md` names the project's checks, its high-risk areas, and the rules reviewers hold it to. The agents are generic; that section is all they need to know about the project.

The loop, as in the demo above:

1. **You ask.** The main session reads the routing section and sends `explorer` to find the code.
2. **The main session plans,** and you approve the plan.
3. **An implementer carries it out:** `careful-implementer` on Opus, because the code is under `src/billing/`, which the project marked high-risk. Anywhere else, `implementer` on Sonnet.
4. **`test-runner` runs the checks** and reports one failing test in three lines. The main session decides the fix; the implementer makes it.
5. **`reviewer` reads the diff** and finds a bug no test caught, with the exact timestamps that trigger it. The main session judges it real, and it gets fixed.
6. **The main session reads only reports and the diff.** In the demo it ends at 24k tokens of context, with 114k tokens of work done on cheaper models.

The rule of thumb: **if the answer can be checked against a plan or a test, subcontract it. If the work is deciding what the plan should be, keep it in the main session.**

## The agents

| Agent | Model | Does | Reports |
| --- | --- | --- | --- |
| `subcontract:explorer` | Haiku | Read-only search | The answer, and `path:line` references |
| `subcontract:test-runner` | Haiku | Runs the project's checks | Pass or fail per check; each failure in a few lines |
| `subcontract:implementer` | Sonnet | Carries out an approved plan: routine code, fixtures, migrations, docs | Files changed; check results; open questions |
| `subcontract:reviewer` | Sonnet | Routine review of the diff | Findings, each with a scenario that fails |
| `subcontract:careful-implementer` | Opus | Carries out an approved plan in high-risk code; tests failure and retry paths | Files changed; the invariants they rely on |
| `subcontract:adversarial-reviewer` | Opus | Deep, hostile review; optionally a second opinion from Codex | A verdict; findings by severity with fixes |

None of them commit, stage everything, or touch other branches, so they are safe in a directory where other sessions also work. The implementers stop and ask when a plan is ambiguous, instead of guessing, and no agent weakens a test to make it pass.

## Install

Install it in each project where you want it, from a shell in the project:

```
claude plugin marketplace add johanviberg/johanviberg-plugins
claude plugin install subcontract@johanviberg-plugins --scope project
```

Inside Claude Code, `/plugin marketplace add johanviberg/johanviberg-plugins` and then `/plugin` do the same through a menu.

`--scope project` turns the plugin on in the project's `.claude/settings.json`, which you can commit. The marketplace itself is added to your own user settings, so each teammate runs the `marketplace add` line once. Use `--scope local` to turn it on only for yourself, or leave the scope out to turn it on in every project.

### Codex in adversarial review

`adversarial-reviewer` can add a second, independent review from the Codex CLI. That sends your diff to OpenAI and needs the `codex` command, so it stays off until you turn it on:

```
/plugin configure subcontract@johanviberg-plugins
```

or pass `--config codex_review=true` to `claude plugin install`. The setting is yours, across projects; a project can still forbid Codex with `Codex review: off` in its routing section. Restart Claude Code after changing it.

## Set up a project

The agents are generic; each project tells them its checks and its high-risk areas in a short section of its `CLAUDE.md`. In the project, ask:

> Set up subcontract in this project.

The `subcontract:setup` skill reads the project, drafts the section, asks you what it could not work out, and writes it once you approve. The section looks like this:

```markdown
## Agent routing

- Checks: `npm run typecheck`, `npm run lint`, then `npm test` (needs `docker compose up db`). Slow suites, only when asked: `npm run test:e2e`.
- High-risk areas (subcontract:careful-implementer): `src/billing/` (amounts and rounding), `src/auth/` (sessions and roles), `db/migrations/`.
- Rules reviewers check: "Rules" in this file.
- Codex review: off. Client code must not leave the company.
- Parallel implementers: off.

Keep the main session for planning and judgment, and hand the rest to the subcontract agents: ...
```

`Codex review: off` in a project overrides the user setting, for code that must not leave the machine.

Restart any running session after setup: `CLAUDE.md` and plugin agents are read when a session starts.

A project set up with subcontract 0.1.0 keeps its old routing section, which lacks the lines on parallel work. Ask for the setup again to redraft it.

## Parallel work

Agent calls sent in one message run at the same time. The routing section tells the main session to use this where it costs nothing extra: work that would run anyway, read-only, and independent.

- Several `explorer` questions that do not depend on each other go out together.
- Once an implementation is done, `test-runner` and `reviewer` run together.

Parallel implementers are off unless a project turns them on with `Parallel implementers: up to 2` (3 at most) in its routing section. When they are on, and an approved plan splits into pieces that share no files and touch no high-risk area, the main session sends an implementer for each piece at once. Each one edits only its own files and skips the checks, and `test-runner` runs them once for the whole batch. Changes in a high-risk area always go to `careful-implementer` one at a time.

They are off by default because they rarely pay. They share one working tree, each one reads the project afresh, and the main session has to check that the pieces fit. Implementing a settled plan is seldom the slow part of a session. Turn them on for a project whose plans often split cleanly, such as one package or service each.

Two habits save more than parallelism does, and the routing section asks for both: small edits of the same kind go to one implementer as a batch, and fixes go back to the implementer that made the change instead of to a new one that has to read everything again.

## Tips

- Run `/clear` between tasks. A long session re-sends its whole history on every turn.
- Keep full test output out of the main session; that is what `test-runner` is for.
- Do not give implementers their own worktree (`isolation: worktree`) for work on a feature branch. A subagent's worktree branches from the default branch, not from your branch or your uncommitted changes, and the implementers never commit, so their work does not come back on its own.
- Plugin agents are named `subcontract:<agent>`, so a copy in a project's `.claude/agents/` shows up as a second agent next to them rather than replacing them. Remove local copies once you use the plugin, so sessions do not have to pick between the two.

## License

MIT. See [LICENSE](LICENSE).
