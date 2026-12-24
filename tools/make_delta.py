"""Ozgun yazi tipi -> yamali yazi tipi FARK dosyasi uretir (Rockstar dosyasi dagitmamak icin).

Kullanim: python -I tools/make_delta.py OZGUN.gfx kurulum/font_fark.bin

Fark dosyasi yalnizca eklenen baytlari ve "ozgun dosyadan su araligi kopyala" komutlarini icerir;
oyuncunun KENDI oyunundan cikardigi font_lib_efigs.gfx olmadan ise yaramaz.
Bicim (little-endian): 'TRD1', SHA256(ozgun) 32B, SHA256(yamali) 32B, komut sayisi u32, komutlar:
  0, konum u32, uzunluk u32   -> ozgunden kopyala
  1, uzunluk u32, baytlar     -> bu baytlari ekle
kurulum/yama.ps1 bunu uygular ve iki SHA256'yi da dogrular.
"""
from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gfxfont import patch_bytes  # noqa: E402

SEED = 16


def make_ops(a: bytes, b: bytes) -> list[tuple]:
    index: dict[bytes, int] = {}
    for i in range(len(a) - SEED, -1, -1):
        index[a[i:i + SEED]] = i
    ops: list[tuple] = []
    lit = bytearray()
    i, expect = 0, 0                     # expect: son kopyanin ozgundeki devami
    while i < len(b):
        key = b[i:i + SEED]
        src = expect if len(key) == SEED and a[expect:expect + SEED] == key else index.get(key, -1)
        if src < 0:
            lit.append(b[i])
            i += 1
            expect += 1
            continue
        n = SEED
        while i + n < len(b) and src + n < len(a) and a[src + n] == b[i + n]:
            n += 1
        if lit:
            ops.append((1, bytes(lit)))
            lit.clear()
        ops.append((0, src, n))
        i += n
        expect = src + n
    if lit:
        ops.append((1, bytes(lit)))
    return ops


def pack(a: bytes, b: bytes, ops: list[tuple]) -> bytes:
    out = bytearray(b"TRD1" + hashlib.sha256(a).digest() + hashlib.sha256(b).digest())
    out += struct.pack("<I", len(ops))
    for op in ops:
        out += struct.pack("<BII", *op) if op[0] == 0 else struct.pack("<BI", 1, len(op[1])) + op[1]
    return bytes(out)


def apply(a: bytes, delta: bytes) -> bytes:
    if delta[:4] != b"TRD1" or hashlib.sha256(a).digest() != delta[4:36]:
        raise ValueError("fark dosyasi bu ozgun dosyaya ait degil")
    n, = struct.unpack_from("<I", delta, 68)
    p, out = 72, bytearray()
    for _ in range(n):
        if delta[p] == 0:
            _, off, ln = struct.unpack_from("<BII", delta, p)
            out += a[off:off + ln]
            p += 9
        else:
            _, ln = struct.unpack_from("<BI", delta, p)
            out += delta[p + 5:p + 5 + ln]
            p += 5 + ln
    if p != len(delta) or hashlib.sha256(out).digest() != delta[36:68]:
        raise ValueError("sonuc dogrulanamadi")
    return bytes(out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    orig = Path(sys.argv[1]).read_bytes()
    new = patch_bytes(orig)
    ops = make_ops(orig, new)
    delta = pack(orig, new, ops)
    assert apply(orig, delta) == new
    Path(sys.argv[2]).write_bytes(delta)
    added = sum(len(o[1]) for o in ops if o[0] == 1)
    print(f"{sys.argv[2]}: {len(delta)} bayt, {len(ops)} komut, eklenen {added} bayt (yamali dosya {len(new)})")
