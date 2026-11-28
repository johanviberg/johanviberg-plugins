---
name: setup
description: Set up subcontract in the current project. Drafts the "Agent routing" section of the project's CLAUDE.md (its checks, high-risk areas, rules, whether Codex review is allowed, and whether implementers may run in parallel) and the line that tells sessions which agent gets which work, then writes them once the user approves. Use when the user asks to set up, configure, or adopt subcontract in a project.
---

# Set up subcontract in this project

The subcontract agents are generic. What they need to know about a project lives in one section of its `CLAUDE.md`, which you draft here with the user.

## 1. Look before asking

Read, without changing anything:
- `CLAUDE.md` (and any `CLAUDE.md` in parent directories that apply), and the README.
- The build files: `package.json` and its workspace files, `Makefile`, `justfile`, `pyproject.toml`, `go.mod`, `Cargo.toml`, CI workflows. CI shows which checks actually gate a change.
- The layout: where the code that handles money, auth, permissions, tenancy, cryptography, migrations, or irreversible external effects lives.
- Any `.claude/agents/` files in the project. Plugin agents are named `subcontract:<agent>`, so a local agent with the same purpose shows up as a duplicate; point out overlaps and suggest removing the local copy.

## 2. Draft the section

Write a draft in this shape, filled from what you found:

```markdown
## Agent routing

- Checks: `<fast checks, in order>`, then `<the test command>`. <prerequisites, such as a database that must be up; limits, such as one test run at a time>. Slow suites, only when asked: `<command>`.
- High-risk areas (subcontract:careful-implementer): <paths or topics, each with a few words on why>.
- Rules reviewers check: <where the project's must-not-break rules are, such as a named section of this file>.
- Codex review: <on | off>. <the reason, if off>
- Parallel implementers: <off | up to N>.

Keep the main session for planning and judgment, and hand the rest to the subcontract agents: run checks through `subcontract:test-runner`, search with `subcontract:explorer`, give an approved plan to `subcontract:careful-implementer` when it touches a high-risk area and to `subcontract:implementer` otherwise, and review with `subcontract:reviewer` before reading the diff yourself (`subcontract:adversarial-reviewer` for changes in a high-risk area).

Send agent calls that do not depend on each other in one message, so they run at the same time: several `subcontract:explorer` questions, or `subcontract:test-runner` and `subcontract:reviewer` once an implementation is done. Give small edits of the same kind to one implementer as a batch rather than one agent each, and send fixes back to the implementer that made the change (with SendMessage) rather than starting a new one. When "Parallel implementers" allows it and an approved plan splits into pieces that share no files and touch no high-risk area, send up to that many `subcontract:implementer` calls in one message, each told it is part of a parallel batch and given the files it owns; then run `subcontract:test-runner` once for the whole batch. Changes in a high-risk area always go one at a time.
```

For example, a small invoicing app might get:

```markdown
- Checks: `npm run typecheck`, `npm run lint`, then `npm test` (needs `docker compose up db`). Slow suites, only when asked: `npm run test:e2e`.
- High-risk areas (subcontract:careful-implementer): `src/billing/` (amounts and rounding), `src/auth/` (sessions and roles), `db/migrations/` (run once against live data).
- Rules reviewers check: "Rules" in this file.
- Codex review: off. Client code must not leave the company.
- Parallel implementers: off.
```

Only list as high-risk what really is; if everything is high-risk, the cheaper agents do nothing. Ask the user about Codex review rather than guessing: it sends the diff to OpenAI, and it only runs if they also turned it on with `/plugin configure subcontract@johanviberg-plugins`.

Ask about parallel implementers too, and recommend `off` unless the project's plans often split into pieces with separate files, such as one module, package, or service each. Parallel implementers share one working tree, each one reads the project afresh, and the main session has to check that the pieces fit, so they pay off only on large plans. If the user wants them, suggest `up to 2`, and no more than 3.

## 3. Ask, then write

Show the draft and ask the user to correct it. Ask only what you could not find out yourself, such as which areas they consider high-risk, whether code may be sent to Codex, and whether to allow parallel implementers.

Once they approve, add the section to the project's `CLAUDE.md` (or the file they name). Change nothing else. Do not commit unless they ask.

Tell them that `CLAUDE.md` and the plugin's agents are read when a session starts, so a session that is already running needs a restart to use them.
