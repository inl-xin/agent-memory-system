# MEMORY.md

<!-- One source of truth: this file OR a local SQLite database, never both.
     Every entry carries a fixed ID, a recall trigger, trust and provenance.
     IDs are never changed or reused. A changed fact supersedes; only typos
     are edited in place. Open commitments live in the task ledger, not here. -->

## Facts

- <!--id:m-001--> <One durable fact, with enough context to stand alone later.> Recall when: <the situation that should bring this entry back to mind>. See also: <related entry IDs>. Trust: <user|verified|untrusted>. Source: <where it came from>. Supersedes: <m-NNN or none>.

## Preferences

- <!--id:m-002--> <A standing preference of the user, attributed to who expressed it.> Recall when: <the situation>. Trust: user. Source: <the user's own words, dated>. Supersedes: none.
