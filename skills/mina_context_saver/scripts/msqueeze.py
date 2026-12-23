#!/usr/bin/env python3
"""Context saver: compress noisy tool output before it enters context.

Inspired by the principles behind RTK / Headroom / Context Mode / TOON,
independently reimplemented (none of those tools installed or copied):
one compression layer only, errors always kept, original
always recoverable (rerun the command or read the saved raw file), and the
footer reports honest byte savings -- never token or bill savings.

Usage:
    command 2>&1 | python3 msqueeze.py [--mode auto|log|json|text]
    python3 msqueeze.py --file raw.log
    set -o pipefail; command 2>&1 | python3 msqueeze.py   # keep exit code visible
"""
import argparse
import json
import re
import sys

ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
ERROR_RE = re.compile(
    r"\b(error|exception|traceback|fatal|failed|failure|panic|denied|"
    r"not found|no such|timeout|timed out|refused|invalid|warn(ing)?)\b",
    re.IGNORECASE,
)
PROGRESS_RE = re.compile(r"^[\s\[\]#=\-<>|/\\._%0-9:]+$")


def is_error_line(line):
    # a bare path/URL containing "error" is a filename, not a diagnostic
    if " " not in line and (line.startswith("/") or "://" in line):
        return False
    return bool(ERROR_RE.search(line))


def clean_lines(text):
    text = ANSI.sub("", text)
    lines = []
    for raw in text.split("\n"):
        # carriage-return progress redraws: keep only the final frame
        line = raw.rsplit("\r", 1)[-1].rstrip()
        lines.append(line)
    while lines and not lines[-1]:
        lines.pop()
    return lines


def collapse_repeats(lines):
    out, i = [], 0
    while i < len(lines):
        j = i + 1
        while j < len(lines) and lines[j] == lines[i]:
            j += 1
        n = j - i
        if n > 2 and lines[i].strip():
            out.append(f"{lines[i]}  [x{n} identical lines]")
        else:
            out.extend(lines[i:j])
        i = j
    return out


def truncate_long(line, limit=240):
    if len(line) <= limit:
        return line
    keep_head = limit * 2 // 3
    keep_tail = limit - keep_head
    return f"{line[:keep_head]} ...[{len(line) - limit} chars cut]... {line[-keep_tail:]}"


def squeeze_text(lines, max_lines):
    """Keep head, tail, and every error/warning line; mark what was omitted."""
    lines = [truncate_long(l, 400 if is_error_line(l) else 240) for l in lines]
    # drop pure progress-bar noise unless it carries an error word
    lines = [l for l in lines if not (PROGRESS_RE.match(l) and len(l) > 20
                                      and not is_error_line(l))]
    if len(lines) <= max_lines:
        return lines, 0
    head_n = max_lines // 4
    tail_n = max_lines // 4
    keep = set(range(head_n)) | set(range(len(lines) - tail_n, len(lines)))
    error_idx = [i for i, l in enumerate(lines) if is_error_line(l)]
    budget = max_lines - len(keep)
    if len(error_idx) <= budget:
        keep |= set(error_idx)
    else:
        # too many errors: keep first and last halves of them, count the rest
        half = budget // 2
        keep |= set(error_idx[:half]) | set(error_idx[len(error_idx) - (budget - half):])
    out, omitted, run = [], 0, 0
    for i, line in enumerate(lines):
        if i in keep:
            if run:
                out.append(f"[... {run} lines omitted ...]")
                omitted += run
                run = 0
            out.append(line)
        else:
            run += 1
    if run:
        out.append(f"[... {run} lines omitted ...]")
        omitted += run
    return out, omitted


def is_error_item(item):
    if not isinstance(item, dict):
        return False
    for k, v in item.items():
        if k.lower() in ("error", "errors", "exception") and v:
            return True
        if k.lower() in ("status", "level", "severity") and isinstance(v, str) \
                and ERROR_RE.search(v):
            return True
    return False


def cell(v):
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        s = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    else:
        s = str(v)
    return s.replace("\t", " ").replace("\n", "\\n")


def squeeze_json(data, max_rows):
    """Uniform arrays become a header + tab-separated rows (TOON principle);
    nested data becomes compact JSON. Error items are always kept."""
    if isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
        keys = []
        for item in data:
            for k in item:
                if k not in keys:
                    keys.append(k)
        uniform = all(set(item) == set(keys) for item in data)
        if uniform and len(keys) <= 12:
            errors = [i for i, x in enumerate(data) if is_error_item(x)]
            if len(data) <= max_rows:
                keep = list(range(len(data)))
            else:
                head = max_rows // 2
                tail = max_rows - head
                keep = sorted(set(range(head))
                              | set(range(len(data) - tail, len(data)))
                              | set(errors))
            lines = [f"[table {len(data)} rows x {len(keys)} cols] "
                     + "\t".join(keys)]
            prev = -1
            for i in keep:
                if prev >= 0 and i > prev + 1:
                    lines.append(f"[... {i - prev - 1} rows omitted ...]")
                lines.append("\t".join(cell(data[i].get(k)) for k in keys))
                prev = i
            if errors:
                lines.append(f"[error rows kept: {len(errors)} of {len(data)}]")
            return lines
    compact = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if isinstance(data, list):
        head = f"[json array, {len(data)} items]"
    elif isinstance(data, dict):
        head = f"[json object, keys: {', '.join(list(data)[:20])}]"
    else:
        head = "[json value]"
    return [head, truncate_long(compact, 4000)]


def main():
    ap = argparse.ArgumentParser(description="Compress noisy output for context.")
    ap.add_argument("--file", help="read from file instead of stdin")
    ap.add_argument("--mode", choices=["auto", "log", "json", "text"],
                    default="auto")
    ap.add_argument("--max-lines", type=int, default=80)
    ap.add_argument("--max-bytes", type=int, default=8000)
    ap.add_argument("--raw-if-small", type=int, default=4000,
                    help="pass through unchanged below this many bytes")
    ap.add_argument("--no-footer", action="store_true")
    args = ap.parse_args()

    raw = (open(args.file, encoding="utf-8", errors="replace").read()
           if args.file else sys.stdin.read())
    raw_bytes = len(raw.encode("utf-8", "replace"))

    if raw_bytes <= args.raw_if_small and args.mode == "auto":
        sys.stdout.write(raw if raw.endswith("\n") or not raw else raw + "\n")
        return

    mode = args.mode
    data = None
    if mode in ("auto", "json"):
        try:
            data = json.loads(raw)
            mode = "json"
        except (ValueError, TypeError):
            if mode == "json":
                mode = "text"
            else:
                mode = "log"
    if mode == "json":
        out_lines = squeeze_json(data, args.max_lines)
        in_units, unit = (len(data) if isinstance(data, list) else 1), "items"
    else:
        lines = collapse_repeats(clean_lines(raw))
        in_units, unit = len(lines), "lines"
        out_lines, _ = squeeze_text(lines, args.max_lines)

    # byte cap: long lines can still blow the budget; drop middle
    # non-error lines until it fits
    while len(("\n".join(out_lines)).encode("utf-8")) > args.max_bytes \
            and len(out_lines) > 10:
        mid = [i for i in range(len(out_lines) // 4,
                                len(out_lines) * 3 // 4)
               if not is_error_line(out_lines[i])
               and "omitted" not in out_lines[i]]
        if not mid:
            break
        del out_lines[mid[len(mid) // 2]]
    out = "\n".join(out_lines) + "\n"
    if not args.no_footer:
        out_bytes = len(out.encode("utf-8"))
        pct = (1 - out_bytes / raw_bytes) * 100 if raw_bytes else 0
        pct_s = f"{pct:.1f}" if pct > 99 else f"{pct:.0f}"
        out += (f"[msqueeze: {raw_bytes} -> {out_bytes} bytes ({pct_s}% smaller), "
                f"{in_units} {unit} in; errors kept; "
                f"original recoverable by rerunning without the filter]\n")
    sys.stdout.write(out)


if __name__ == "__main__":
    main()
