"""Cevirileri LML dize dosyasina derler.

Kullanim:
  python -I tools/build.py                 -> ../lml/turkce_yama/strings_tr.gxt2
  python -I tools/build.py --identity      -> ceviri yerine ingilizce (round-trip testi icin)
  python -I tools/build.py --charset       -> tools/charset.txt'yi kaynaktan yeniden uret
  python -I tools/build.py --out DOSYA     -> baska bir yere yaz
  python -I tools/build.py --no-dotted   -> ı/İ -> i/I (yalnizca yamali yazi tipi KURULU DEGILSE; bkz. FONT_FALLBACK)

Girdiler:
  source_en/*.txt          ingilizce kaynak (OpenIV)
  ceviri/index.tsv         hash -> ayni metnin cevrildigi hash   (yoksa work/index.tsv)
  ceviri/*.tr.tsv          ceviriler (0xHASH<TAB>turkce)         (yoksa work/done/*.tr.tsv)
  tools/upper_keys.txt     oyunun kendisi BUYUTTUGU anahtarlar (bir satirda bir 0xHASH);
                           bunlar kelime bazinda (Turkce i->İ, ingilizce i->I) onceden buyutulur.

Turkce kelimelerdeki kucuk i, yamali yazi tipindeki ayri bir harfe (U+0268) yazilir; ingilizce
adlar duz i kalir. Boylece buyuk harfli yazi tiplerinde "HİKÂYE" ama "SOCIAL CLUB" gorunur
(ayrinti: tools/trletters.py, tools/gfxfont.py).

Cikti satiri: '0xHASH = metin'  (UTF-8, BOM yok, CRLF). LML'in etiket adi hash'lemesi
guvenilmez oldugu icin her zaman hash yazilir.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rdrtext import load_all  # noqa: E402
from trletters import mark_turkish_i, turkish_vocab, upper_words  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT.parent
DEFAULT_OUT = GAME / "lml" / "turkce_yama" / "strings_tr.gxt2"


def unescape(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s) and s[i + 1] in "\\t":
            out.append("\t" if s[i + 1] == "t" else "\\")
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def tr_upper(s: str) -> str:
    """Turkce buyuk harf; ~etiket~ ve <etiket> iclerine dokunmaz."""
    out, depth_tilde, in_angle = [], False, False
    for ch in s:
        if ch == "~":
            depth_tilde = not depth_tilde
        elif ch == "<":
            in_angle = True
        elif ch == ">":
            in_angle = False
        if depth_tilde or in_angle or ch in "~<>":
            out.append(ch)
        elif ch == "i":
            out.append("İ")
        elif ch == "ı":
            out.append("I")
        else:
            out.append(ch.upper())
    return "".join(out)


# Oyunun ozgun yazi tiplerinde 'ı' (U+0131) ve 'İ' (U+0130) glifi YOK: ekranda kutu gorunur.
# tools/gfxfont.py bu glifleri font_lib_efigs.gfx'e ekler (lml\turkce_yama\font_lib_efigs.gfx).
# Yamali yazi tipi kurulmazsa --no-dotted ile en yakin harfe (i/I) cevrilir.
FONT_FALLBACK = str.maketrans({"ı": "i", "İ": "I"})


def keep_edges(original: str, new: str) -> str:
    lead = original[: len(original) - len(original.lstrip())]
    trail = original[len(original.rstrip()):]
    return lead + new.strip() + trail


def load_translations(done: Path) -> dict[int, str]:
    tr: dict[int, str] = {}
    for f in sorted(done.glob("*.tr.tsv")):
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            if "\t" not in line or not line.startswith("0x"):
                continue
            h, text = line.split("\t", 1)
            tr[int(h, 16)] = unescape(text)
    return tr


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--identity", action="store_true")
    ap.add_argument("--charset", action="store_true")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--no-dotted", dest="dotted", action="store_false",
                    help="ı/İ -> i/I (yamali yazi tipi kurulu degilse kutu gorunmesin diye)")
    ap.add_argument("--only-translated", action="store_true",
                    help="cevrilmemis (ingilizce ile ayni) satirlari yazma; oyun kendi metnini gosterir (dagitim icin)")
    a = ap.parse_args(argv)

    tables = load_all(ROOT / "source_en")
    source: dict[int, str] = {}
    for rows in tables.values():
        for _k, h, text in rows:
            source.setdefault(h, text)

    if a.charset:
        chars = sorted({c for t in source.values() for c in t if c not in "\r\n"})
        (ROOT / "tools" / "charset.txt").write_text("".join(chars), encoding="utf-8")
        print(f"charset.txt: {len(chars)} karakter")
        return 0

    owner: dict[int, int] = {}
    data = ROOT / "ceviri" if (ROOT / "ceviri").is_dir() else ROOT / "work" / "done"
    idx = data / "index.tsv" if data.name == "ceviri" else ROOT / "work" / "index.tsv"
    if idx.exists():
        for line in idx.read_text(encoding="utf-8").splitlines():
            h, o = line.split("\t")
            owner[int(h, 16)] = int(o, 16)
    tr = {} if a.identity else load_translations(data)
    upper_file = ROOT / "tools" / "upper_keys.txt"
    upper = set()
    if upper_file.exists():
        upper = {int(l.split()[0], 16) for l in upper_file.read_text(encoding="utf-8").splitlines()
                 if l.strip() and not l.startswith("#")}

    pairs = {h: (tr[owner.get(h, h)], en) for h, en in source.items() if owner.get(h, h) in tr}
    vocab = turkish_vocab(pairs.values()) if a.dotted else None

    lines = ["#RDR2 Turkce Yama - otomatik uretildi (tools/build.py). Elle duzenlemeyin."]
    translated = 0
    for h, en in source.items():
        text = en
        if a.only_translated and (h not in pairs or keep_edges(en, pairs[h][0]) == en):
            continue
        if h in pairs:
            text = keep_edges(en, pairs[h][0])
            translated += 1
            if not a.dotted:
                if h in upper:
                    text = tr_upper(text)
                text = text.translate(FONT_FALLBACK)
            elif h in upper:
                text = upper_words(text, en, vocab)       # kelime bazinda: Turkce i->İ, ingilizce i->I
            else:
                text = mark_turkish_i(text, en, vocab)    # Turkce kelimelerde i -> TR_I (bkz. trletters)
        lines.append(f"0x{h:08X} = {text}")

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    print(f"{a.out}: {len(source)} satir, {translated} cevrili ({translated * 100 // max(1, len(source))}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
