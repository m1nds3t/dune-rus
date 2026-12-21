"""Compare the partial Russian translation with a local Workshop installation."""
import re
import sys
from collections import Counter
from pathlib import Path

if __package__:
    from .loc_reader import DEFAULT, ROOT, entries, skipped
else:
    from loc_reader import DEFAULT, ROOT, entries, skipped

# A closing tag can immediately precede text, e.g. "#!Blades".
TOKEN = re.compile(r'\$[^$]+\$|@[^\s!]+!|#!|#\w+|\\n|\[[^\]]+\]')
INFLECTED = re.compile(r"\[Concept\(\s*'([\w.]+)'\s*,\s*'[^'\[\]]+'\s*\)\|E\]")


def tokens(text):
    # A Russian display form must still link to the same concept.
    return Counter(TOKEN.findall(INFLECTED.sub(r"[\1|E]", text)))


# Only these custom tooltips add native CK3 formatting to plain English.
decorations = {
    "dune_om7.0001.a.tt": "[stress_i] #N #! [stress|E]",
    "dune_om7.0001.b.tt": "[GetModifier('dune_om7_voices_heard').GetNameWithTooltip] [learning_i] #P #! [intrigue_i] #P #!",
    "dune_om7.0001.c.tt": "[GetModifier('dune_om7_guided').GetNameWithTooltip] [stress_i] #P #!",
    "dune_om7a.0001.a.tt": "#P #!",
    "dune_om7a.0001.b.tt": "#P #!",
    "dune_om7a.0001.c.tt": "[stress_i] #P #! [stress|E]",
}
for skill in ("diplomacy", "martial", "stewardship", "intrigue", "learning"):
    decorations[f"dune_om7a.0002.{skill}.tt"] = (
        f"[GetModifier('dune_om7a_counsel_{skill}').GetNameWithTooltip] [{skill}_i] #P #!"
    )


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
supplement = target / "dune_ru_interface_l_russian.yml"
extra_keys = set()
required_ui = set("""
guild_collective_noun sietch_fremen_collective_noun arrakeen_fremen_collective_noun
deep_desert_fremen_collective_noun Iqrami pam_saint_title_noun_plural_other
ADVENTURER VASSAL_TOOLTIP CV_REALM_TYPE_HOF FAITH_VIEW_SUB_WINDOW_SAINTS_HEADER TRADE_MARKET_NAME
hold_court.0021.t
""".split())
ui_refs = set()
paths = sorted(target.rglob("*.yml"))
if not paths:
    sys.exit("No Russian files")
for path in paths:
    if path == supplement:
        for n, key, version, value in entries(path, True):
            if (key in keys or key in extra_keys or not value.strip() or
                    (key not in required_ui and not key.startswith("dune_ru_")) or
                    value.count("[") != value.count("]") or version != "0"):
                sys.exit(f"{path}:{n} {key}: invalid Russian supplement")
            extra_keys.add(key)
            ui_refs.update(re.findall(r"\bdune_ru_\w+", value))
        continue
    origin = path.relative_to(target).with_name(path.name.replace("_l_russian.", "_l_english."))
    if origin not in english:
        sys.exit(f"No source file for {path}")
    for n, key, version, value in entries(path, True):
        where = f"{path.name}:{n} {key}"
        if key in translated or key not in english[origin]:
            sys.exit(f"{where}: duplicate or unknown key")
        old_version, old = english[origin][key]
        # Some hidden labels deliberately contain one space. Preserve it exactly.
        if version != old_version or (old and not value.strip() and value != old):
            sys.exit(f"{where}: version mismatch or empty value")
        # Vanilla Russian CK3 uses this marker for mercenary company articles.
        expected = decorations.get(key, "")
        if (key.startswith("mercenary_company_dune_") and key.endswith("_article")
                and old.strip() == "the" and value == "$POSSESSIVE_SPECIAL$"):
            expected = value
        # Match vanilla Russian activity_adult_education_host_an_a.
        if (key in {f"dune_activity_academy_{school}_host_an_a"
                    for school in ("visit", "bg", "suk", "ginaz")}
                and old == "an" and value == "$host_activity_a$"):
            expected = value
        if tokens(value) != tokens(old) + tokens(expected):
            sys.exit(f"{where}: check formatting or substitutions")
        translated.add(key)
missing_ui = (required_ui | ui_refs) - extra_keys
if missing_ui:
    sys.exit("Missing Russian UI keys: " + ", ".join(sorted(missing_ui)))
print(f"EN {len(files)} files, RU {len(paths)} files. Keys: {len(translated)}/{len(keys)}")
if extra_keys:
    print(f"Additional Russian UI keys: {len(extra_keys)}")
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
