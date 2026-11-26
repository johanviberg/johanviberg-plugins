#!/usr/bin/env python3
"""Writes docs/subcontract/demo.cast: a synthetic, scripted session.

The project (an invoicing app), the files, the findings, and the token
counts are invented to show the flow; they are not a recording or a benchmark.
Render it with: agg --theme asciinema --font-size 16 --idle-time-limit 3 demo.cast demo.gif
"""
import json, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs/subcontract/demo.cast"
W, H = 100, 34
R = "\x1b[0m"; B = "\x1b[1m"; DIM = "\x1b[2m"
GRN = "\x1b[32m"; RED = "\x1b[31m"; YEL = "\x1b[33m"; CYN = "\x1b[36m"; MAG = "\x1b[35m"; BLU = "\x1b[34m"; GRY = "\x1b[90m"
MODEL = {"haiku": GRN, "sonnet": BLU, "opus": MAG}

t = 0.0
events = []

def out(s, delay=0.0):
    global t
    t += delay
    events.append([round(t, 3), "o", s])

def line(s="", delay=0.25):
    out(s + "\r\n", delay)

def typed(s, cps=38):
    for ch in s:
        out(ch, 1 / cps)

def clear():
    out("\x1b[2J\x1b[H", 0.1)

def agent(name, model, task):
    line(f"{B}●{R} {B}subcontract:{name}{R} {MODEL[model]}({model}){R} {GRY}{task}{R}", 0.6)
    out(f"  {GRY}⎿  working…{R}", 0.3)

def done(lines, stats, wait=1.6):
    out("\r\x1b[2K", wait)
    first = True
    for l in lines:
        line(("  ⎿  " if first else "     ") + l, 0.12)
        first = False
    line(f"     {GRY}{stats}{R}", 0.12)
    line("", 0.1)

def main_says(s, delay=0.7):
    line(f"{B}●{R} {s}", delay)

# Prompt
out(f"{GRY}~/acme-invoicing{R} {B}${R} ", 0.3)
typed("claude")
line("", 0.4)
line(f"{GRY}  main session · plugins: subcontract@johanviberg-plugins{R}", 0.4)
line("", 0.1)
out(f"{B}>{R} ", 0.5)
typed("Add late fees to overdue invoices: 1.5% per started month after the due date, capped at 10%.")
line("", 0.5)
line("", 0.1)

main_says(f"CLAUDE.md, Agent routing: {YEL}src/billing/ is high-risk{R}. Finding the code first.")
line("", 0.1)
agent("explorer", "haiku", "where are overdue invoices and totals computed?")
done([
    f"Overdue invoices: {CYN}src/billing/overdue.ts:14{R} (findOverdue)",
    f"Totals: {CYN}src/billing/totals.ts:22{R} (invoiceTotal); amounts are integer cents,",
    f"{CYN}src/billing/money.ts:3{R}. Credit notes are invoices with a negative principal.",
], "6 tool uses · 4.1k tokens · 9s")

main_says(f"{B}Plan{R}")
for s in [
    f"1. lateFee(invoice, asOf) in {CYN}src/billing/late-fee.ts{R}, in integer cents, rounding half up",
    f"2. add it in invoiceTotal when {CYN}invoice.lateFeesEnabled{R}",
    "3. tests: due today, one day late, 31 days, the cap, a credit note",
]:
    line("  " + s, 0.25)
out(f"  {YEL}Approve the plan?{R} ", 0.4)
typed("yes", 6)
line("", 0.4)
line("", 0.1)

agent("careful-implementer", "opus", "carry out the plan in src/billing/")
done([
    f"Changed {CYN}late-fee.ts{R} (new), {CYN}totals.ts{R}, {CYN}late-fee.test.ts{R} (new, 9 tests)",
    "Invariants: the fee never exceeds 10% of the principal; it counts from the due date",
    "in the invoice's time zone; computing it twice gives the same cents.",
], "31 tool uses · 58.2k tokens · 3m 12s", wait=2.4)

agent("test-runner", "haiku", "typecheck, lint, test")
done([
    f"typecheck {GRN}passed{R} · lint {GRN}passed{R} · test {RED}failed 1 of 214{R}",
    f"{CYN}late-fee.test.ts:41{R} a credit note gets no fee",
    f"  expected {GRN}0{R}, received {RED}-150{R}   at lateFee ({CYN}src/billing/late-fee.ts:18{R})",
], "3 tool uses · 2.3k tokens · 41s")

main_says("A credit note's principal is negative, so the fee must be 0 when principal ≤ 0.")
agent("careful-implementer", "opus", "return 0 for principal ≤ 0")
done(["Guarded late-fee.ts:16; all checks pass."], "7 tool uses · 9.6k tokens · 48s", wait=1.4)

agent("reviewer", "sonnet", "review the diff")
done([
    f"{RED}bug{R} {CYN}src/billing/totals.ts:31{R}: invoiceTotal passes new Date() to lateFee,",
    "so a PDF and its email can show different totals. Due 2026-01-31: PDF rendered",
    "2026-02-28 23:59:59 says 150, email sent 00:00:01 says 300.",
], "12 tool uses · 18.7k tokens · 1m 05s")

main_says("Real. Take asOf from the invoice's issue run, not the clock.")
agent("careful-implementer", "opus", "thread asOf through invoiceTotal")
done([f"Changed {CYN}totals.ts{R}, {CYN}pdf.ts{R}, {CYN}email.ts{R}; 2 tests added; all checks pass."],
     "14 tool uses · 21.4k tokens · 1m 30s", wait=1.6)

main_says(f"{GRN}Done.{R} Late fees on overdue invoices, capped at 10%; 216 tests pass.")
line("", 0.1)
line(f"  {GRY}main session context   {R}{B}24k tokens{R}", 0.3)
line(f"  {GRY}subcontracted          {R}114k tokens  {GRN}haiku 6k{R} · {BLU}sonnet 19k{R} · {MAG}opus 89k{R}", 0.2)
line(f"  {GRY}(synthetic session: the project and the numbers are invented){R}", 0.2)
out("", 4.0)

header = {"version": 2, "width": W, "height": H, "title": "subcontract: a synthetic session",
          "env": {"TERM": "xterm-256color", "SHELL": "/bin/zsh"}}
with open(OUT, "w") as f:
    f.write(json.dumps(header) + "\n")
    for e in events:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
print(f"{OUT} ({t:.1f}s, {len(events)} events)")
