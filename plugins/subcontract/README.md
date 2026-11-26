# subcontract

A Claude Code plugin that keeps your strongest model for planning and judgment, and subcontracts the rest to subagents on cheaper models.

In a long coding session, most of the tokens go to reading test logs, searching files, writing routine code, and reviewing it. None of that needs the largest model. subcontract gives each kind of work to an agent pinned to the cheapest model that does it well. Its file dumps and logs stay in the agent's own context, and only a short report comes back. The main session stays small, so every turn is cheaper and faster, and you run out of quota later.

## The agents

| Agent | Model | Does |
| --- | --- | --- |
| `subcontract:test-runner` | Haiku | Runs the project's checks and reports only the failures |
| `subcontract:explorer` | Haiku | Read-only search, answered with `path:line` references |
| `subcontract:implementer` | Sonnet | Carries out an approved plan: routine code, fixtures, migrations, docs |
| `subcontract:reviewer` | Sonnet | Routine review; each finding comes with a scenario that fails |
| `subcontract:careful-implementer` | Opus | Carries out an approved plan in the project's high-risk code |
| `subcontract:adversarial-reviewer` | Opus | Deep, hostile review, optionally with a second opinion from Codex |

The main session, on whichever model you run it, writes the plans, answers the hard questions, and reads only the reports and the diff.

**Rule of thumb:** if the answer can be checked against a plan or a test, subcontract it. If the work is deciding what the plan should be, keep it in the main session.

None of the agents commit, stage everything, or touch other branches, so they are safe in a directory that other sessions also work in.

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

Keep the main session for planning and judgment, and hand the rest to the subcontract agents: ...
```

`Codex review: off` in a project overrides the user setting, for code that must not leave the machine.

Restart any running session after setup: `CLAUDE.md` and plugin agents are read when a session starts.

## Tips

- Run `/clear` between tasks. A long session re-sends its whole history on every turn.
- Keep full test output out of the main session; that is what `test-runner` is for.
- Run independent pieces of work in parallel, each implementer in its own worktree.
- Plugin agents are named `subcontract:<agent>`, so a copy in a project's `.claude/agents/` shows up as a second agent next to them rather than replacing them. Remove local copies once you use the plugin, so sessions do not have to pick between the two.

## License

MIT. See [LICENSE](LICENSE).
