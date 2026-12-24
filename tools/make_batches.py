"""Ingilizce kaynak tablolari ceviri paketlerine (batch) boler.

Kullanim:  python -I tools/make_batches.py [--words 4000]
Girdi : source_en/*.txt   (OpenIV 'Export to Text' ciktisi)
Cikti : work/todo/bNNNN.tsv  ve  work/index.tsv (hash -> ingilizce metnin sahibi hash)

Ayni ingilizce metin yalnizca bir kez cevrilir; digerleri build sirasinda ondan kopyalanir.
Paket satir bicimi:
    @table <tablo_adi>            (baglam icin; cevrilmez)
    0xHASH<TAB>ingilizce metin
TAB karakteri metin icinde \\t olarak kacirilir.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rdrtext import load_all  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WORDLESS = re.compile(r"[A-Za-z]{2}")
TAGS = re.compile(r"~[^~]*~|<[^>]*>")


def escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("\t", "\\t")


def needs_translation(text: str) -> bool:
    return bool(WORDLESS.search(TAGS.sub("", text)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", type=int, default=4000, help="paket basina yaklasik kelime")
    args = ap.parse_args()

    tables = load_all(ROOT / "source_en")
    work = ROOT / "work"
    for d in ("todo", "wip", "done"):
        p = work / d
        if p.exists() and any(p.iterdir()) and d != "todo":
            raise SystemExit(f"{p} bos degil; once mevcut isi bitirin/arsivleyin.")
    if (work / "todo").exists():
        shutil.rmtree(work / "todo")
    (work / "todo").mkdir(parents=True)
    (work / "wip").mkdir(exist_ok=True)
    (work / "done").mkdir(exist_ok=True)

    owner_of_text: dict[str, int] = {}
    index_lines = []
    batches: list[list[str]] = []
    cur: list[str] = []
    cur_words = 0
    cur_table = None

    for tname, rows in tables.items():
        for _key, h, text in rows:
            core = text.strip()
            if core in owner_of_text:
                index_lines.append(f"0x{h:08X}\t0x{owner_of_text[core]:08X}")
                continue
            owner_of_text[core] = h
            index_lines.append(f"0x{h:08X}\t0x{h:08X}")
            if not needs_translation(core):
                continue  # sayi/etiket: build ingilizceyi aynen kullanir
            if cur_table != tname:
                cur.append(f"@table {tname}")
                cur_table = tname
            cur.append(f"0x{h:08X}\t{escape(core)}")
            cur_words += len(core.split())
            if cur_words >= args.words:
                batches.append(cur)
                cur, cur_words, cur_table = [], 0, None
    if cur:
        batches.append(cur)

    for i, b in enumerate(batches, 1):
        (work / "todo" / f"b{i:04d}.tsv").write_text("\n".join(b) + "\n", encoding="utf-8")
    (work / "index.tsv").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    n = sum(1 for b in batches for l in b if not l.startswith("@"))
    print(f"{len(batches)} paket, {n} cevrilecek satir, {len(index_lines)} toplam hash")


if __name__ == "__main__":
    main()
