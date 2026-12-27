"""Prepare the optional Workshop-dependent files in a clean GitHub download."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from .dynasty_names import stage_surnames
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
    target = ROOT / "common"
    if target.exists() or target.is_symlink():
        parser.error("Папка common уже существует. Используйте чистую копию перевода.")
    with TemporaryDirectory(dir=ROOT) as folder:
        stage = Path(folder)
        add_sign_tooltips(mod, stage)
        stage_surnames(mod, stage)
        (stage / "common").rename(target)
    print("Фамилии и подсказки подготовлены.")


if __name__ == "__main__":
    main()
