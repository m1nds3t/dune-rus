"""Use Russian standalone faith names on the planet panel of the fief contest."""
import re
from pathlib import Path

PANEL = Path("gui/custom_gui/dune_contest_planet_info.gui")
ROW = re.compile(r'(?m)^([^#\r\n]*\bdune_gp_(faith|culture)_idx\b[^\r\n]*?\btext\s*=\s*")(\w+)"')


def planet_panel(mod):
    # Keep the original selectors, conditions, line endings and BOM intact.
    original = (mod / PANEL).read_bytes().decode("utf-8")
    labels = {"culture": set(), "faith": set()}

    def standalone(match):
        prefix, kind, key = match.groups()
        if kind == "faith":
            key = key.removesuffix("_adj") + "_adj"
        labels[kind].add(key)
        return f'{prefix}{key}"'

    panel, count = ROW.subn(standalone, original)
    if count != 35 or len(labels["culture"]) != 18 or len(labels["faith"]) != 17:
        raise ValueError(f"{PANEL}: review planet labels for the new Workshop version")
    return panel, labels


def stage_planet_panel(mod, stage):
    target = stage / PANEL
    if target.resolve().is_relative_to(mod.resolve()):
        raise ValueError("Cannot write to the original mod")
    panel, _ = planet_panel(mod)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(panel.encode("utf-8"))
