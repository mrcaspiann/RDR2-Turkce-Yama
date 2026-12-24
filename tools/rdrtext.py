"""RDR2 metin tablolari (OpenIV 'Export to Text' ciktisi) icin ortak yardimcilar.

OpenIV her .yldb tablosunu 'ANAHTAR = metin' satirlari olarak disari aktarir.
Anahtar ya bir etiket adidir (PM_QUIT_GAME) ya da 0x ile baslayan 32-bit hash'tir.
Dosyalar UTF-8 ya da Windows-1252 olabilir (OpenIV dosya basina secer).

LML'in dize degistirme ozelligi etiket adlarini her zaman dogru hash'lemedigi icin
yama dosyalari HER ZAMAN 0xXXXXXXXX bicimindeki hash anahtarlariyla yazilir.
"""
from __future__ import annotations

import re
from pathlib import Path

LINE_RE = re.compile(r"^(\S+) = (.*)$")


def joaat(s: str) -> int:
    """Rockstar 'one-at-a-time' hash'i (kucuk harfe cevirerek)."""
    h = 0
    for b in s.lower().encode("utf-8"):
        h = (h + b) & 0xFFFFFFFF
        h = (h + (h << 10)) & 0xFFFFFFFF
        h ^= h >> 6
    h = (h + (h << 3)) & 0xFFFFFFFF
    h ^= h >> 11
    h = (h + (h << 15)) & 0xFFFFFFFF
    return h


def key_to_hash(key: str) -> int:
    if key.lower().startswith("0x"):
        return int(key, 16)
    return joaat(key)


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def parse_table(path: Path) -> list[tuple[str, int, str]]:
    """[(orijinal_anahtar, hash, metin)] dondurur; sira korunur."""
    out = []
    for line in read_text(path).splitlines():
        m = LINE_RE.match(line)
        if m:
            out.append((m.group(1), key_to_hash(m.group(1)), m.group(2)))
    return out


def load_all(src_dir: Path) -> dict[str, list[tuple[str, int, str]]]:
    return {p.stem: parse_table(p) for p in sorted(src_dir.glob("*.txt"))}
