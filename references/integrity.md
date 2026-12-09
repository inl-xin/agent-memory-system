# Integrity, backups and migration

## Checksums

- Keep a manifest file, `INTEGRITY.json`, at the root of any synced file set.
  It lists the SHA-256 of every file plus an HMAC signature over the list.
- Keep the signing key on the local machine only, with owner-only file
  permissions. Never put the key in the synced set, in a cloud note, or in
  memory files.
- Store a per-row HMAC code in each ledger row, computed over the row's ID
  and content.
- Verify on a schedule and before relying on a copy. Any mismatch, or a
  manifest whose head does not match the last recorded sync, is treated as
  suspected tampering: stop, report to the user, and do not sync, restore or
  overwrite until the user decides.

## What never travels

- Signing keys never enter the synced set or any mirror.
- Memory files themselves are working data, not publishable content. A public
  package of this method ships the method and blank templates only, never the
  user's actual memory content.

## Backups

- Back up the memory file and the ledgers database daily.
- Keep the last several backups locally and one backup as a fixed file in an
  off-site drive folder, so the restore target is unambiguous.

## Migration

- When replacing a component (a storage backend, a sync target, a ledger
  format), run the old and the new in parallel for a fixed observation
  period, with the new one read-checked against the old.
- Freeze the old component read-only during the observation period instead of
  deleting it.
- Let the user decide retirement after the observation period ends clean.
- Edits made by hand on the mirror side are detected and logged for the
  user's decision, never pulled back automatically.
