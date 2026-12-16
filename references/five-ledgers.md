# The five ledgers

The ledgers live in one local SQLite database beside the workspace. The memory source of truth may be that database itself or a local file; pick one, the ledgers reconcile against it by fixed ID either way. They are
the agent's own working manuals, not deliverables for the user. Reports to the
user give conclusions and cite ledger numbers as provenance, never links that
make the user dig through the ledger.

## The five books

- **Memory ledger.** Memory entries by fixed ID — the full text when the database is the source of truth, a synced index when a file is. Sync reconciles by ID, so a rename stays an ordinary field update.
- **Rule book.** Standing rules and rulings, one record each, ADR style: the
  background, the alternatives that were rejected, what would overturn the
  rule, and where it is enforced. Numbered R-001 and up.
- **Task board.** Everything in a waiting state: waiting on a reply, on a
  recovery, on a date, on a decision. Each row names what wakes it up, such as
  a scheduled check. Closed rows are marked closed, never deleted.
- **Mistake log.** Mistakes and near misses, numbered E-001 and up, each with
  the cause and the guard that now prevents a repeat. Register in the same
  turn the mistake is found.
- **Skill registry.** The agent's own skills with their status and a change
  log. System skills get an index line only. Update in the same turn a skill
  is created, changed or retired.

## Routing before work

Check the ledger that matches the task before starting:

- A rule or a ruling: the rule book.
- Something pending or waiting: the task board.
- How a skill is used or whether it still applies: the skill registry.
- A lesson from a similar past failure: the mistake log.
- A fact or a person: the memory ledger (and its per-topic files when file-sourced).

## Gate levels

- **L1, act directly.** Reversible, low stakes, no outside party involved.
- **L2, check the same kind first.** Before changing a page, a script or a
  job, search for sibling pages, fields and upstream and downstream users of
  the same thing, and set the scope once.
- **L3, full check plus rehearsal.** Irreversible or outward actions get the
  full gate from the skill body: memory check, ledger check, and a dry run
  where one exists.

## Field discipline

- Task board status is an enum (`pending | in_progress | blocked | done |
  cancelled`); detail goes in a note field. `days_waiting` is derived from
  the start date at scan time, and overdue is a derived flag that never
  overwrites the status it annotates.
- Mistake log recurrence is a plain number (0 = first time). Reviews are due
  on an escalating cadence (7 / 30 / 90 days) and a due review raises a
  `needs_review` flag in the daily scan instead of waiting for an audit.
- The skill registry is reconciled against the skills directory by count and
  name in the daily scan, so a skill created without a registry entry is
  caught the next morning.
- A small problem-types table (`PT-01`, `PT-02`, ...) counts how often each
  failure class recurs across audits; the third occurrence of a class is an
  architecture task, not another data cleanup.

## Sync

- Render derived views from the source and reconcile the ledgers every few minutes,
  silently. A sync with no summary does not count as success.
- Keep one verification code per row, computed as in `integrity.md`. A row
  whose code does not verify is reported, never silently repaired.
