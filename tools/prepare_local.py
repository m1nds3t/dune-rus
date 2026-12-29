"""Prepare the optional Workshop-dependent files in a clean GitHub download."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from .dynasty_names import stage_surnames
from .given_names import stage_historical_names
from .investiture import stage_planet_panel
from .loc_reader import DEFAULT, ROOT
from .prophecy import add_sign_tooltips


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path, nargs="?", default=DEFAULT)
    mod = parser.parse_args().mod.resolve()
    if ROOT.resolve().is_relative_to(mod):
        parser.error("Папка перевода должна находиться за пределами оригинала.")
    if 'version="0.24.010"' not in (mod / "descriptor.mod").read_text(encoding="utf-8-sig").splitlines():
        parser.error("Для этой сборки нужна версия 0.24.010 оригинального мода.")
    targets = [ROOT / "common", ROOT / "history", ROOT / "gui"]
    for target in targets:
        if target.exists() or target.is_symlink():
            parser.error(f"Папка {target.name} уже существует. Используйте чистую копию перевода.")
    with TemporaryDirectory(dir=ROOT) as folder:
        stage = Path(folder)
        add_sign_tooltips(mod, stage)
        stage_surnames(mod, stage)
        stage_historical_names(mod, stage)
        stage_planet_panel(mod, stage)
        for target in targets:
            (stage / target.name).rename(target)
    print("Имена, фамилии, подсказки и окно инвеституры подготовлены.")


if __name__ == "__main__":
    main()
