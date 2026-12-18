"""List missing CK3 strings in small, read-only batches."""
import argparse
import sys
from collections import defaultdict
from itertools import islice
from pathlib import Path

if __package__:
    from .loc_reader import DEFAULT, ROOT, entries, skipped
else:
    from loc_reader import DEFAULT, ROOT, entries, skipped


def collect(source, target, pattern, prefix):
    russian = {}
    for path in sorted(target.rglob("*.yml")):
        for _, key, _, value in entries(path, True):
            if key in russian:
                sys.exit(f"Duplicate Russian key: {key}")
            russian[key] = value

    memory = defaultdict(set)
    missing = {}
    seen = set()
    files = sorted(source.rglob("*.yml"))
    if not files:
        sys.exit(f"No English files in {source}")
    matched = False
    for path in files:
        name = path.relative_to(source)
        selected = name.match(pattern)
        matched |= selected
        # Like check.py, use the last definition of each key within a file.
        original = {k: v for _, k, _, v in entries(path)}
        for key, text in original.items():
            if key in russian:
                if text and russian[key].strip():
                    memory[text].add(russian[key])
            elif selected and key.startswith(prefix) and key not in seen:
                missing.setdefault(name.as_posix(), []).append((key, text))
                seen.add(key)
    if not matched:
        sys.exit(f"No files matching {pattern}")
    if skipped:
        print(f"Skipped {len(skipped)} unparsed lines, first: {skipped[0]}", file=sys.stderr)
    return missing, memory


def batch(missing, memory, offset, limit, chars):
    rows = ((name, key, text) for name, items in missing.items() for key, text in items)
    last = None
    numbers = {}
    used = 0
    for i, (name, key, text) in enumerate(islice(rows, offset, offset + limit), 1):
        header = f"[{name}]\n" if name != last else ""
        if text in numbers:
            line = f"{key} = #{numbers[text]}"
        else:
            numbers[text] = i
            line = f"#{i} {key} {text}"
            options = memory.get(text)
            if options:
                line += " → " + (next(iter(options)) if len(options) == 1 else f"({len(options)} вариантов)")
        block = header + line
        if used and used + len(block) + 1 > chars:
            break
        yield block
        used += len(block) + 1
        last = name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, default=DEFAULT, help="Workshop mod root")
    parser.add_argument("--file", default="*.yml", help="English filename or glob")
    parser.add_argument("--prefix", default="", help="Key prefix")
    parser.add_argument("--list", action="store_true", help="List files and missing counts only")
    parser.add_argument("--offset", type=int, default=0, help="Skip this many results")
    parser.add_argument("--limit", type=int, default=20, help="Max keys or files per page")
    parser.add_argument("--chars", type=int, default=4000, help="Text budget, always print first row whole")
    args = parser.parse_args()
    if args.offset < 0 or min(args.limit, args.chars) < 1:
        parser.error("Use a nonnegative offset and positive limit and chars")
    missing, memory = collect(args.mod / "localization/english", ROOT / "localization/replace/russian",
                              args.file, args.prefix)
    total = sum(map(len, missing.values()))
    print(f"Осталось ключей: {total}, файлов: {len(missing)}")
    if args.list:
        rows = (f"{len(items)} {name}" for name, items in missing.items())
        page = islice(rows, args.offset, args.offset + args.limit)
        size = len(missing)
    else:
        page = batch(missing, memory, args.offset, args.limit, args.chars)
        size = total
    end = args.offset
    for line in page:
        print(line)
        end += 1
    if end < size:
        print(f"Далее: --offset {end}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
