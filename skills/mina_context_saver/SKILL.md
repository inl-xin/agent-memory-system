# Context Saver

A small token-saving layer for AI agents, inspired by the principles
behind RTK, Headroom, Caveman, Context Mode and TOON. This is an
independent reimplementation: none of those tools is installed or copied,
and nothing here implies endorsement by their authors. No proxy, no hook
into the runtime, no persona change. One compression layer per output,
never stacked.

## The five layers

1. **Keep big output out (Context Mode principle).** Before running a command
   whose output may exceed ~4 KB or ~80 lines, plan the filter first:
   count, grep, head/tail, or pipe through `scripts/msqueeze.py`. Raw data
   stays in the shell or a file; only the summary and key lines enter context.
2. **Compress noisy commands (RTK principle).** File lists, `git log/diff`,
   test runs, build logs and search dumps go through msqueeze: ANSI and
   progress noise stripped, repeated lines collapsed, head + tail + every
   error/warning line kept, omissions marked with counts.
3. **Structure before prose (Headroom + TOON principles).** Uniform JSON
   arrays become a header plus tab-separated rows; nested JSON becomes
   compact JSON; error items are always kept. Use this when feeding batches
   of records to another model or a subagent. Deeply nested data stays compact JSON
   (table form is bigger there).
4. **Terse inside, natural outside (Caveman principle, inverted).** Prompts
   to other models and subagents are conclusion-first and structured;
   reports back are short. The user-facing voice never changes.
5. **Memory already does this.** Resident memory-file budget, demoted pointer
   lines, database recall on demand. Do not duplicate it; keep entries lean.

## How to run it

```bash
set -o pipefail; <command> 2>&1 | python3 skills/mina_context_saver/scripts/msqueeze.py
python3 skills/mina_context_saver/scripts/msqueeze.py --file raw.log
```

- Output under 4 KB passes through unchanged; small output gains nothing.
- The footer reports byte savings only. Never present it as token or bill
  savings, and never quote a vendor percentage as your own result.
- If rerunning is expensive or impossible (one-off state, long job), save
  the raw output to a file first and squeeze the file, so the original
  stays recoverable. Name the path when reporting.

## Never compress

- Exact error diagnostics on first look when the precise wording matters;
  squeeze only after the error lines are known to survive, or read raw.
- Credentials, hashes, IDs, account numbers, code about to be edited,
  the user's own words, financial or legal records where every row counts.
- Anything the user asked to see in full.

## Verify

- After squeezing, check the footer counts against expectation and confirm
  error lines and the exit code survived (`pipefail` above).
- If a squeezed result looks incomplete, rerun raw for that slice instead
  of guessing. Compression is a lens, not a source of truth.
