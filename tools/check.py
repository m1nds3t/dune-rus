"""Compare the partial Russian translation with a local Workshop installation."""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = Path(r"C:\SteamLibrary\steamapps\workshop\content\1158310\3803513625")
ENTRY = re.compile(r'\s*([^\s:#]+):(\d*)\s*"((?:[^"\\]|\\.)*)"\s*(?:#.*)?')
# Some Workshop entries use unescaped quotes for dialogue.
SOURCE_DIALOGUE = re.compile(r'\s*([^\s:#]+):(\d*)\s*"(.*)"\s*(?:#.*)?')
# A closing tag can immediately precede text, e.g. "#!Blades".
TOKEN = re.compile(r'\$[^$]+\$|@[^\s!]+!|#!|#\w+|\\n|\[[^\]]+\]')
INFLECTED = re.compile(r"\[Concept\(\s*'([\w.]+)'\s*,\s*'[^'\[\]]+'\s*\)\|E\]")


def tokens(text):
    # A Russian display form must still link to the same concept.
    return Counter(TOKEN.findall(INFLECTED.sub(r"[\1|E]", text)))


def entries(path, strict=False):
    raw = path.read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    if strict and (not raw.startswith(b"\xef\xbb\xbf") or lines[:1] != ["l_russian:"]):
        sys.exit(f"{path}: expected UTF-8 BOM and l_russian:")
    for n, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#") or line.strip() in ("l_english:", "l_russian:"):
            continue
        match = ENTRY.fullmatch(line)
        if not strict and not match:
            match = SOURCE_DIALOGUE.fullmatch(line)
        if not match:
            if strict:
                sys.exit(f"{path}:{n}: invalid line")
            skipped.append((path, n))
            continue
        yield n, *match.groups()


skipped = []
source = (Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT) / "localization/english"
files = sorted(source.rglob("*.yml"))
if not files:
    sys.exit(f"No English files in {source}")
english = {}
for path in files:
    english[path.relative_to(source)] = {k: (v, s) for _, k, v, s in entries(path)}
keys = {k for group in english.values() for k in group}
target = ROOT / "localization/replace/russian"
translated = set()
paths = sorted(target.rglob("*.yml"))
if not paths:
    sys.exit("No Russian files")
for path in paths:
    origin = path.relative_to(target).with_name(path.name.replace("_l_russian.", "_l_english."))
    if origin not in english:
        sys.exit(f"No source file for {path}")
    for n, key, version, value in entries(path, True):
        where = f"{path.name}:{n} {key}"
        if key in translated or key not in english[origin]:
            sys.exit(f"{where}: duplicate or unknown key")
        old_version, old = english[origin][key]
        if version != old_version or (old and not value.strip()):
            sys.exit(f"{where}: version mismatch or empty value")
        if tokens(value) != tokens(old):
            sys.exit(f"{where}: check formatting or substitutions")
        translated.add(key)
print(f"EN {len(files)} files, RU {len(paths)} files. Keys: {len(translated)}/{len(keys)}")
if skipped:
    print(f"Unparsed English lines: {len(skipped)}. First: {skipped[0]}")


def scripts(folder):
    return "\n".join(
        re.sub(r"#.*", "", file.read_text("utf-8-sig"))
        for file in sorted((source.parents[1] / "common" / folder).rglob("*.txt"))
    )


def check_bookmarks():
    cards = scripts("bookmarks/bookmarks")
    houses = scripts("dynasty_houses")
    titles = set(re.findall(r"(?m)^\s*(bm_\w+)\s*=", cards))
    required = set(re.findall(r"(?m)^\s*(bm_group_\w+)\s*=", scripts("bookmarks/groups")))
    for tab in titles:
        required.update((tab, tab + "_desc"))
    names = re.findall(r'\bname\s*=\s*"?(bookmark_\w+)', cards)
    if not names or not titles:
        sys.exit("No Dune bookmarks found")
    for name in names:
        required.update((name, name + "_subheading", name + "_desc"))
    for field, key in re.findall(r'(?m)^\s*(culture|religion|government|title|dynasty_house)\s*=\s*"?(\w+)', cards):
        if field == "dynasty_house":
            match = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*=\s*\{[^}]*?\bname\s*=\s*"?(\w+)', houses)
            if not match:
                sys.exit(f"Unknown dynasty house: {key}")
            required.add(match[1])
        else:
            required.add(key)
            if field == "government":
                required.add(key + "_with_icon")
            elif field == "religion":
                required.add(key + "_adj")
    missing = required - translated
    if missing:
        sys.exit("Missing bookmark keys: " + ", ".join(sorted(missing)))
    print(f"Bookmarks: {len(names)} characters, {len(required)} keys checked")


if __name__ == "__main__":
    check_bookmarks()
