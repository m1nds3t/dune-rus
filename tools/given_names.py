"""Check given names in cultures, character history and scripted character creation."""
import re
from pathlib import Path


HISTORY = Path("history/characters")
# CK3 localization keys use ASCII without spaces. Only replace the name on
# these exact character records, never other mentions or script references.
ALIASES = {
    "05_dune_book2_10189_cast.txt": {
        6700020: ("Gaius Helen", "dune_ru_given_gaius_helen"),
    },
    "07_dune_map2c_minor_houses.txt": {
        6501284: ("Temogen Ur", "dune_ru_given_temogen_ur"),
        6501673: ("Cáel", "dune_ru_given_cael"),
        6501674: ("Morrígan", "dune_ru_given_morrigan"),
        6502001: ("Éléonore", "dune_ru_given_eleonore"),
    },
}


CHARACTER_TOKEN = re.compile(r'[{}]|"[^"]*"|\bname\s*=\s*(?:"([^"]+)"|([\w-]+))')


def scripted_names(text):
    # Only direct fields of create_character are names. Its after_creation
    # block often contains unrelated variable names and nested effects.
    for match in re.finditer(r'\bcreate_character\s*=\s*\{', text):
        depth = 1
        for token in CHARACTER_TOKEN.finditer(text, match.end()):
            if token[0] == "{":
                depth += 1
            elif token[0] == "}":
                depth -= 1
                if not depth:
                    break
            elif depth == 1 and token.lastindex:
                yield token[1] or token[2]
    for match in re.finditer(r'\bchange_first_name\s*=\s*("([^"]+)"|[\w-]+)', text):
        yield match[2] or match[1]


def given_keys(mod):
    def scripts(folder):
        for path in (mod / folder).rglob("*.txt"):
            yield re.sub(r"#.*", "", path.read_text("utf-8-sig"))

    pools = {name for text in scripts("common/culture/name_lists")
             for block in re.findall(r"\b(?:fe)?male_names\s*=\s*\{([^}]*)\}", text)
             for name in re.findall(r'"([^"]+)"', block)}
    history = {name for text in scripts(HISTORY)
               for name in re.findall(r'(?m)^\s*name\s*=\s*"([^"\n]+)"', text)}
    scripted = set()
    for folder in ("common", "events"):
        for path in (mod / folder).rglob("*.txt"):
            raw = path.read_bytes()
            if b"create_character" in raw or b"change_first_name" in raw:
                scripted.update(scripted_names(re.sub(r"#.*", "", raw.decode("utf-8-sig"))))
    aliases = dict(pair for records in ALIASES.values() for pair in records.values())
    if not pools or not aliases.keys() <= history:
        raise ValueError("Check culture pools and historical names against Workshop")
    return pools | scripted | (history - aliases.keys()) | set(aliases.values())


def russian_name(text):
    return bool(text.strip() and re.fullmatch(r"[А-Яа-яЁё’ -]+", text))


def verify_given_names(mod, names, translated):
    missing = names - translated
    aliases = {key for records in ALIASES.values() for _, key in records.values()}
    if aliases & missing:
        raise ValueError(f"Missing historical names: {sorted(aliases & missing)}")
    # A standalone checkout may have the Workshop data but no local CK3.
    steam = next((p for p in mod.resolve().parents if p.name.lower() == "steamapps"), None)
    if steam:
        base = steam / "common/Crusader Kings III/game/localization/russian"
    if not steam or not base.is_dir():
        print("CK3 base localization unavailable: no check for inherited names")
        return
    for path in base.rglob("*.yml"):
        for key, text in re.findall(r'(?m)^[ \t]*([^\s:#]+):\d*\s*"([^"\n]*)"', path.read_text("utf-8-sig")):
            if key in missing and russian_name(text):
                missing.remove(key)
    if missing:
        raise ValueError(f"Missing Russian given names: {sorted(missing)}")
    print(f"Given names checked (including CK3): {len(names)}")


def stage_historical_names(mod, stage):
    if stage.resolve().is_relative_to(mod.resolve()):
        raise ValueError("Build outside Workshop")
    for filename, records in ALIASES.items():
        path = HISTORY / filename
        original = (mod / path).read_bytes().decode("utf-8")
        result = original
        for character, (name, alias) in records.items():
            anchor = rf'(?m)(^[ \t]*{character}\s*=\s*\{{\s*name\s*=\s*"){re.escape(name)}"'
            result, count = re.subn(anchor, rf'\g<1>{alias}"', result)
            if count != 1 or alias in original:
                raise ValueError(f"Check {character} in {filename} against Workshop")
        restored = result
        for name, alias in records.values():
            restored = restored.replace(f'"{alias}"', f'"{name}"')
        if restored != original:
            raise ValueError(f"Unexpected changes in {filename}")
        dest = stage / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(result.encode("utf-8"))
