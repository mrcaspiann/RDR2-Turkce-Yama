"""Ceviri dosyalarinda etiket / yer tutucu kontrolu.

Kullanim:  python -I tools/check_tags.py strings/        (klasor veya .csv dosyalari)
CSV bicimi: hash,en,tr  (UTF-8). Bos 'tr' satirlari atlanir.
Cikis kodu: 0 = sorun yok, 1 = en az bir hata.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

TAG_RE = re.compile(
    r"~[^~\s]*~"                       # ~INPUT_JUMP~, ~s~, ~n~, ~1~
    r"|%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[sdifuxXc%]"  # printf
    r"|<[^<>]+>"                       # <font ...>, <br>, </font>
    r"|\{\d+\}"                        # {0}
    r"|\\n"                            # literal \n
)


def tags(text: str) -> Counter:
    return Counter(TAG_RE.findall(text))


def check_file(path: Path) -> list[str]:
    errors = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for lineno, row in enumerate(csv.DictReader(f), start=2):
            en, tr = row.get("en") or "", row.get("tr") or ""
            if not tr:
                continue
            a, b = tags(en), tags(tr)
            if a != b:
                missing = a - b
                extra = b - a
                errors.append(
                    f"{path.name}:{lineno} [{row.get('hash')}] "
                    f"eksik={dict(missing)} fazla={dict(extra)}"
                )
            if tr.count("~") % 2:
                errors.append(f"{path.name}:{lineno} [{row.get('hash')}] tek sayida '~'")
    return errors


def main(argv: list[str]) -> int:
    files: list[Path] = []
    for a in argv or ["strings"]:
        p = Path(a)
        files += sorted(p.rglob("*.csv")) if p.is_dir() else [p]
    errors = [e for f in files for e in check_file(f)]
    for e in errors:
        print(e)
    print(f"{len(files)} dosya, {len(errors)} hata")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
