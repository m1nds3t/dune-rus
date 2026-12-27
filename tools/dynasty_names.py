"""Russian surname keys from the Workshop culture lists."""
import re
from pathlib import Path

LIST = Path("common/culture/name_lists/00_dune_name_lists.txt")
BLOCK = re.compile(r"\bdynasty_names\s*=\s*\{[^}]*\}")
# CK3 localization keys cannot contain spaces. Keep punctuation in display names.
ALIASES = {
    "de Vries": "dune_ru_dyn_de_vries",
    "Bene Tleilax": "dune_ru_dyn_bene_tleilax",
    "O'Garee": "dune_ru_dyn_ogaree",
    "D'artanna": "dune_ru_dyn_dartanna",
    "D'murjzin": "dune_ru_dyn_dmurjzin",
}
# Names already translated by the Russian base game.
VANILLA = set("""Aurelian Cassius Crassus Drusus Evangelos Fabian Gallus Hiradi Kazimierz
Khazim Lucius Marcian Marcus Quintus Severus Tariq Valens Wahida Zafir Rabban Khazar
Aran Hanan Zahrun Kallis""".split())


def surname_keys(mod):
    source = (mod / LIST).read_text(encoding="utf-8-sig")
    names = {name for block in BLOCK.findall(re.sub(r"#.*", "", source))
             for name in re.findall(r'"([^"]+)"', block)}
    return {ALIASES.get(n, n) for n in names - VANILLA} | {"dynn_dune_aramsham"}


def stage_surnames(mod, stage):
    if stage.resolve().is_relative_to(mod.resolve()):
        raise ValueError("Build outside Workshop")
    raw = (mod / LIST).read_bytes().decode("utf8")
    def replace(block):
        return re.sub(r'"([^"]+)"', lambda m: '"' + ALIASES[m[1]] + '"' if m[1] in ALIASES else m[0], block[0])
    result = BLOCK.sub(replace, raw)
    check = result
    for name, key in ALIASES.items():
        if '"' + key + '"' not in result or key in raw:
            raise ValueError(f"Check surname {name} against Workshop")
        check = check.replace('"' + key + '"', '"' + name + '"')
    if check != raw:
        raise ValueError("Unexpected change to culture names")
    dest = stage / LIST
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(result.encode("utf8"))
