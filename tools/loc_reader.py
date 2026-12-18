"""Read CK3 localization files without modifying them."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = Path(r"C:\SteamLibrary\steamapps\workshop\content\1158310\3803513625")
ENTRY = re.compile(r'\s*([^\s:#]+):(\d*)\s*"((?:[^"\\]|\\.)*)"\s*(?:#.*)?')
# Some Workshop entries use unescaped quotes for dialogue.
SOURCE_DIALOGUE = re.compile(r'\s*([^\s:#]+):(\d*)\s*"(.*)"\s*(?:#.*)?')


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
