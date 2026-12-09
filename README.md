# Agent Memory System

A durable long-term memory method for AI agents, packaged as a Muse skill.

The short version: one local file is the only source of truth, every memory
entry carries a fixed ID that never changes, every entry states when it should
be recalled, five small ledgers beside the memory file track rules, waiting
items, mistakes and skills, irreversible actions are gated on a memory check,
and every synced copy carries a checksum so tampering is detected instead of
silently absorbed.

## Why

Agent memory usually fails in boring ways. An automatic cleanup quietly
rewrites or demotes an entry. The same fact gets stored twice and the copies
drift apart. A sync renames a title and orphans the row. A copy gets edited
somewhere else and nobody knows which version is real. This method is built
to make each of those failures structurally impossible, or at least loud.

## The method

1. **One source of truth.** A single local file, `MEMORY.md`. Everything else
   (a database, a spreadsheet, a cloud note) is a mirror. Mirrors sync outward
   only and never write back. When copies disagree, the local file wins.
2. **Fixed IDs.** Every entry gets an ID such as `m-001` at birth. IDs never
   change and are never reused after deletion. Renames and merges are ordinary
   field updates because sync reconciles by ID, not by title.
3. **Recall triggers.** Every entry states when it should be recalled, in one
   line: the situation that should bring it back to mind. Entries also link to
   related entries with "see also" pointers. A memory with no trigger is a
   memory that will never fire when it matters.
4. **Five ledgers.** Beside the memory file, five small ledgers live in a
   local SQLite database: the memory index, the rule book (decisions and
   standing rules, one record each), the task board (everything waiting on
   something), the mistake log, and the skill registry. Before starting work,
   check the ledger that matches the task type.
5. **A hard gate before irreversible actions.** Before sending a message for
   the user, spending money, or deleting or overwriting anything, check the
   relevant memory entries and past communications first. This is a circuit in
   the workflow, not a reminder that depends on remembering.
6. **Checksums and backups.** Synced copies carry per-row verification codes
   and the file set carries a signed hash manifest. A mismatch is treated as
   suspected tampering: stop, report, never silently overwrite or restore.
   Back up daily, keep several local copies and one off-site copy. When
   replacing a component, run the old and new in parallel for a while before
   retiring the old one.

## Layout of this repo

- `SKILL.md` holds the skill instructions an agent follows.
- `skill.yaml` is the skill descriptor.
- `templates/MEMORY.md` is a starter memory file with the entry format.
- `references/five-ledgers.md` describes the five ledgers and the check-first
  routing.
- `references/integrity.md` describes the checksum, backup and migration
  rules.

## Use it

Copy this folder into your agent's skills directory (for Muse,
`~/workspace/custom-skills/agent_memory_system/`), keep `MEMORY.md` in your
workspace root, and create the ledgers database the first time the skill runs.

## License

MIT
