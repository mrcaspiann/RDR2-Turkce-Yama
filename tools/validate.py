"""Bir ceviri paketinin ciktisini kontrol eder.

Kullanim:  python -I tools/validate.py work/wip/<ajan>/b0001.tsv work/wip/<ajan>/b0001.tr.tsv
Cikis kodu 0 = gecerli. Hatalar tek tek yazdirilir; ceviren duzeltip tekrar calistirir.

Kurallar:
  * girdideki her 0xHASH ciktida tam bir kez bulunur, fazlasi yok
  * etiketler/yer tutucular (~...~, %s, <...>, {0}, \\n) birebir ayni sayida korunur
  * ingilizcesi TAMAMEN BUYUK harf olan metin ceviride de tamamen buyuk harf olur
    (Turkce buyutme: i->I degil i->İ, ı->I)
  * ceviride TAB ya da satir sonu yok (TAB gerekiyorsa \\t yazilir)
  * oyun fontunda olmayan karakterler kullanilmaz
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

TAG_RE = re.compile(
    r"~[^~\s]*~"
    r"|%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[sdifuxXc%]"
    r"|<[^<>]+>"
    r"|\{\d+\}"
    r"|\\n"
)
HASH_LINE = re.compile(r"^(0x[0-9A-Fa-f]{8})\t(.*)$")
# Izin verilen karakterler: ingilizce kaynakta gecen her karakter + Turkce harfler.
# (tools/charset.txt, build.py --charset ile uretilir.) Kaynakta olmayan karakter
# fontta olmayabilir; ornegin '·' oyunda kutu olarak gorundu.
TURKISH = set("çÇğĞıİöÖşŞüÜâÂîÎûÛ")
_cs = Path(__file__).with_name("charset.txt")
ALLOWED = (set(_cs.read_text(encoding="utf-8")) | TURKISH) if _cs.exists() else None
FORBIDDEN_HINT = "kaynakta olmayan karakter; duz ASCII noktalama kullan"


def tags(s: str) -> Counter:
    return Counter(TAG_RE.findall(s))


def letters(s: str) -> str:
    return "".join(ch for ch in TAG_RE.sub("", s) if ch.isalpha())


def read_pairs(path: Path) -> dict[str, str]:
    out = {}
    dup = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip() or line.startswith("@") or line.startswith("#"):
            continue
        m = HASH_LINE.match(line)
        if not m:
            raise ValueError(f"{path.name}:{n}: bicim hatali (0xHASH<TAB>metin bekleniyor): {line[:80]!r}")
        h = m.group(1).upper().replace("0X", "0x")
        if h in out:
            dup.append(h)
        out[h] = m.group(2)
    if dup:
        raise ValueError(f"{path.name}: tekrarlanan hash: {dup[:5]}")
    return out


def validate(src: Path, dst: Path) -> list[str]:
    errs = []
    try:
        en = read_pairs(src)
        tr = read_pairs(dst)
    except ValueError as e:
        return [str(e)]
    missing = [h for h in en if h not in tr]
    extra = [h for h in tr if h not in en]
    if missing:
        errs.append(f"eksik {len(missing)} satir: {missing[:10]}")
    if extra:
        errs.append(f"fazla {len(extra)} satir: {extra[:10]}")
    for h, e in en.items():
        t = tr.get(h)
        if t is None:
            continue
        if not t.strip():
            errs.append(f"{h}: bos ceviri")
            continue
        if tags(e) != tags(t):
            errs.append(f"{h}: etiket uyusmuyor  en={dict(tags(e))}  tr={dict(tags(t))}")
        le, lt = letters(e), letters(t)
        if len(le) > 1 and le.isupper() and not lt.isupper() and lt:
            errs.append(f"{h}: ingilizce TAMAMEN BUYUK, ceviri degil: {t!r}")
        bad = sorted({c for c in t if ALLOWED is not None and c not in ALLOWED})
        if bad:
            errs.append(f"{h}: yasak karakter {bad} ({FORBIDDEN_HINT})")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    errs = validate(Path(argv[0]), Path(argv[1]))
    for e in errs[:200]:
        print(e)
    print("GECERLI" if not errs else f"{len(errs)} HATA")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
