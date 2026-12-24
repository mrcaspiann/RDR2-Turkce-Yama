"""Scaleform GFX (SWF) icindeki sikistirilmis yazi tiplerine (DefineCompactedFont, etiket 1005)
Turkce 'ı' (U+0131) ve 'İ' (U+0130) gliflerini ekler.

Oyunun yazi tiplerinde bu iki harf yoktur. Bu arac, kullanicinin KENDI oyun dosyasindan
cikarilmis font_lib_efigs.gfx'i okur ve her yazi tipine:
  ı = 'i' glifinin noktasiz hali (en ustteki kontur atilir)
  İ = 'I' glifi + 'i' glifinin noktasi (yatayda ortalanip buyuk harf yuksekligine tasinir)
ekler. Rockstar dosyasi dagitilmaz; yalnizca bu donusum araci dagitilir.

Kullanim:
  python -I tools/gfxfont.py info   GIRDI.gfx            -> yazi tiplerini ve glif durumunu listeler
  python -I tools/gfxfont.py check  GIRDI.gfx            -> ayristir + yeniden yaz = bayt-bayt ayni mi
  python -I tools/gfxfont.py patch  GIRDI.gfx CIKTI.gfx  -> ı/İ ekle

Bicim (Scaleform FontCompactor), tumu little-endian:
  etiket 1005 verisi: FontId u16, sonra:
  Name        NUL ile biten dize
  Flags u16, NominalSize u16, Ascent s16, Descent s16, Leading s16
  NumGlyphs u32, GlyphBytesLen u32, GlyphBytes[GlyphBytesLen]
  GlyphInfo[NumGlyphs]: Code u16, AdvanceX s16, GlyphPos u32   (Code'a gore sirali)
  kalan baytlar (kerning vb.) degistirilmeden kopyalanir
  GlyphPos ve kontur referanslari Name'in basindan sayilir (glif verisi = Name+1+18 bayt sonra).
  Glyph:   BBox SInt15[4], NumContours UInt15, Contour[]
  Contour: MoveX SInt15, MoveY SInt15, UInt30 r:
             r cift -> r>>1 kenar satir ici gelir (ilk baytin alt 4 biti = tur -> uzunluk)
             r tek  -> kenarlar (r>>1) konumundaki baska bir konturdan paylasilir
Dogrulama: 18 yazi tipinin tamami bayt-bayt geri yazilir; hesaplanan BBox'lar dosyadakilerle
0-3 birim icinde ortusur (fark egri kontrol noktalarindan).
Oyun icinde: lml\\<mod>\\install.xml -> <StreamingFile>font_lib_efigs.gfx</StreamingFile>
"""
from __future__ import annotations

import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

TAG_COMPACTED_FONT = 1005
EDGE_SIZES = [2, 3, 2, 3, 2, 3, 4, 5, 3, 4, 5, 6, 7, 8, 9, 10]   # tur -> bayt


# ---------------------------------------------------------------- SWF etiketleri
@dataclass
class Tag:
    code: int
    data: bytes
    long_hdr: bool


def parse_swf(buf: bytes) -> tuple[bytes, list[Tag]]:
    if buf[:3] not in (b"GFX", b"FWS"):
        raise ValueError(f"desteklenmeyen imza {buf[:3]!r} (sikistirilmis CFX/CWS desteklenmiyor)")
    nbits = buf[8] >> 3
    pos = 8 + (5 + 4 * nbits + 7) // 8 + 4
    header = buf[:pos]
    tags: list[Tag] = []
    while pos < len(buf):
        cl, = struct.unpack_from("<H", buf, pos)
        code, ln = cl >> 6, cl & 0x3F
        long_hdr = ln == 0x3F
        if long_hdr:
            ln, = struct.unpack_from("<I", buf, pos + 2)
        hl = 6 if long_hdr else 2
        tags.append(Tag(code, buf[pos + hl: pos + hl + ln], long_hdr))
        pos += hl + ln
        if code == 0:
            break
    if pos != len(buf):
        raise ValueError(f"etiketler dosya sonunda bitmiyor ({pos} != {len(buf)})")
    return header, tags


def write_swf(header: bytes, tags: list[Tag]) -> bytes:
    out = bytearray(header)
    for t in tags:
        ln = len(t.data)
        if t.long_hdr or ln >= 0x3F:
            out += struct.pack("<HI", (t.code << 6) | 0x3F, ln)
        else:
            out += struct.pack("<H", (t.code << 6) | ln)
        out += t.data
    struct.pack_into("<I", out, 4, len(out))
    return bytes(out)


# ---------------------------------------------------------------- degisken uzunluklu sayilar
def rd_u15(b: bytes, p: int) -> tuple[int, int]:
    v = b[p]
    if not v & 1:
        return v >> 1, p + 1
    return (v | b[p + 1] << 8) >> 1, p + 2


def rd_s15(b: bytes, p: int) -> tuple[int, int]:
    v = b[p]
    if not v & 1:
        return (v - 256 if v & 0x80 else v) >> 1, p + 1
    v |= b[p + 1] << 8
    return (v - 65536 if v & 0x8000 else v) >> 1, p + 2


def rd_u30(b: bytes, p: int) -> tuple[int, int]:
    n = (b[p] & 3) + 1
    v = int.from_bytes(b[p:p + n], "little")
    return v >> 2, p + n


def rd_s30(b: bytes, p: int) -> tuple[int, int]:
    n = (b[p] & 3) + 1
    v = int.from_bytes(b[p:p + n], "little", signed=True)
    return v >> 2, p + n


def wr_s15(v: int) -> bytes:
    if -64 <= v < 64:
        return bytes([(v << 1) & 0xFF])
    if not -16384 <= v < 16384:
        raise ValueError(f"SInt15 tasmasi: {v}")
    return struct.pack("<h", (v << 1) | 1)


def wr_u15(v: int) -> bytes:
    return wr_s15(v) if v < 64 else struct.pack("<H", (v << 1) | 1)


def wr_s30(v: int) -> bytes:
    for n in (1, 2, 3, 4):
        lo, hi = -(1 << (8 * n - 3)), (1 << (8 * n - 3))
        if lo <= v < hi:
            return ((v << 2) | (n - 1)).to_bytes(n, "little", signed=True)
    raise ValueError(f"SInt30 tasmasi: {v}")


wr_u30 = wr_s30


# ---------------------------------------------------------------- glifler
@dataclass
class Contour:
    x: int
    y: int
    nedges_raw: int          # okunan UInt30: bit0=0 -> (sayi<<1), bit0=1 -> (akis konumu<<1)|1 (paylasilan kontur)
    edges: bytes             # satir ici kodlanmis kenarlar (referansta bos)
    geom: bytes = b""        # geometri icin cozulmus kenarlar (referansta hedeften kopya)

    @property
    def is_ref(self) -> bool:
        return bool(self.nedges_raw & 1)


@dataclass
class Glyph:
    bbox: tuple[int, int, int, int]
    contours: list[Contour]
    raw: bytes = b""         # dosyadan okunan ozgun baytlar (degismemis glif aynen yazilir)

    def encode(self) -> bytes:
        if self.raw:
            return self.raw
        out = bytearray()
        for v in self.bbox:
            out += wr_s15(v)
        out += wr_u15(len(self.contours))
        for c in self.contours:
            out += wr_s15(c.x) + wr_s15(c.y) + wr_u30(c.nedges_raw) + c.edges
        return bytes(out)


def read_edges(b: bytes, p: int, n: int) -> int:
    for _ in range(n):
        p += EDGE_SIZES[b[p] & 0xF]
    return p


def decode_glyph(b: bytes, p: int, base: int) -> tuple[Glyph, int]:
    """b = glif verisi; base = glif verisinin akistaki (Name'den itibaren) konumu."""
    p0 = p
    bb = []
    for _ in range(4):
        v, p = rd_s15(b, p)
        bb.append(v)
    nc, p = rd_u15(b, p)
    cs = []
    for _ in range(nc):
        x, p = rd_s15(b, p)
        y, p = rd_s15(b, p)
        raw, p = rd_u30(b, p)
        if raw & 1:                                   # onceki bir konturun kenarlarini paylas
            t = (raw >> 1) - base
            n, q = rd_u30(b, t)
            if n & 1:
                raise ValueError("ic ice kontur referansi")
            cs.append(Contour(x, y, raw, b"", b[q:read_edges(b, q, n >> 1)]))
        else:
            start = p
            p = read_edges(b, p, raw >> 1)
            cs.append(Contour(x, y, raw, b[start:p], b[start:p]))
    return Glyph(tuple(bb), cs, b[p0:p]), p


def edge_points(c: Contour) -> list[tuple[int, int]]:
    """Konturun koselerini (kontrol noktalari dahil) mutlak koordinat olarak dondurur."""
    pts = [(c.x, c.y)]
    x, y = c.x, c.y
    e, p = c.geom, 0
    while p < len(e):
        t = e[p] & 0xF
        n = EDGE_SIZES[t]
        v = int.from_bytes(e[p:p + n], "little") >> 4
        bits = n * 8 - 4

        def take(w: int) -> int:
            nonlocal v
            r = v & ((1 << w) - 1)
            v >>= w
            return r - (1 << w) if r & (1 << (w - 1)) else r

        if t in (0, 1):                       # yatay
            x += take(bits)
        elif t in (2, 3):                     # dikey
            y += take(bits)
        elif t in (4, 5, 6, 7):               # dogru
            w = bits // 2
            x += take(w); y += take(w)
        else:                                 # egri: kontrol + bitis
            w = bits // 4
            cx, cy, ax, ay = take(w), take(w), take(w), take(w)
            pts.append((x + cx, y + cy))
            x, y = x + cx + ax, y + cy + ay
        pts.append((x, y))
        p += n
    return pts


# ---------------------------------------------------------------- yazi tipi
@dataclass
class Font:
    font_id: int
    name: bytes
    hdr: bytes                       # Flags..Leading (10 bayt)
    glyphs: list[Glyph]
    infos: list[list[int]]           # [code, advance, index]
    tail: bytes                      # kerning vb. (aynen)
    raw_glyph_pos: list[int] = field(default_factory=list)

    @property
    def nice_name(self) -> str:
        return self.name.decode("utf-8", "replace")


def parse_font(data: bytes) -> Font:
    fid, = struct.unpack_from("<H", data, 0)
    end = data.index(b"\0", 2)
    name = data[2:end]
    p = end + 1
    hdr = data[p:p + 10]
    p += 10
    ng, gl = struct.unpack_from("<II", data, p)
    p += 8
    gb = data[p:p + gl]
    p += gl
    raw = []
    for i in range(ng):
        code, adv, pos = struct.unpack_from("<HhI", data, p + i * 8)
        raw.append((code, adv, pos))
    p += ng * 8
    tail = data[p:]
    # GlyphPos, Name'in basindan (FontId'den sonra) sayilir: glif verisi oncesi = base bayt
    base = len(name) + 1 + 10 + 8
    by_pos: dict[int, int] = {}
    glyphs: list[Glyph] = []
    q = 0
    while q < len(gb):
        by_pos[q + base] = len(glyphs)
        g, q = decode_glyph(gb, q, base)
        glyphs.append(g)
    if q != len(gb):
        raise ValueError(f"{name!r}: glif verisi tasti ({q} != {len(gb)})")
    infos = []
    for code, adv, pos in raw:
        if pos not in by_pos:
            raise ValueError(f"{name!r}: U+{code:04X} glif konumu {pos} bir glif basina denk gelmiyor")
        infos.append([code, adv, by_pos[pos]])
    return Font(fid, name, hdr, glyphs, infos, tail, [r[2] for r in raw])


def encode_font(f: Font) -> bytes:
    base = len(f.name) + 1 + 10 + 8
    gb = bytearray()
    pos = []
    for g in f.glyphs:
        pos.append(len(gb) + base)
        gb += g.encode()
    out = bytearray(struct.pack("<H", f.font_id) + f.name + b"\0" + f.hdr)
    out += struct.pack("<II", len(f.infos), len(gb)) + gb
    for code, adv, idx in sorted(f.infos, key=lambda r: r[0]):
        out += struct.pack("<HhI", code, adv, pos[idx])
    out += f.tail
    return bytes(out)


# ---------------------------------------------------------------- ı / İ uretimi
def bbox_of(contours: list[Contour]) -> tuple[int, int, int, int]:
    pts = [pt for c in contours for pt in edge_points(c)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def shift(c: Contour, dx: int, dy: int) -> Contour:
    return Contour(c.x + dx, c.y + dy, c.nedges_raw, c.edges, c.geom)


def split_dot(g: Glyph) -> tuple[list[Contour], list[Contour]] | None:
    """'i' glifini (govde, nokta) konturlarina ayirir. Nokta = govdenin tamamen ustundeki kontur(lar).
    y ekseni asagi dogru artar (ust = kucuk y)."""
    if len(g.contours) < 2:
        return None
    boxes = [bbox_of([c]) for c in g.contours]
    # en buyuk alanli kontur govdedir
    body_i = max(range(len(boxes)), key=lambda i: (boxes[i][2] - boxes[i][0]) * (boxes[i][3] - boxes[i][1]))
    body_top = boxes[body_i][1]
    dot = [c for c, b in zip(g.contours, boxes) if b[3] <= body_top]
    body = [c for c, b in zip(g.contours, boxes) if b[3] > body_top]
    if not dot or not body:
        return None
    return body, dot


def _set_glyph(f: Font, code: int, adv: int, g: Glyph) -> None:
    """Glifi sona ekler; kod zaten varsa (bos glif) kaydini yeni glife yonlendirir."""
    f.glyphs.append(g)
    for r in f.infos:
        if r[0] == code:
            r[1], r[2] = adv, len(f.glyphs) - 1
            return
    f.infos.append([code, adv, len(f.glyphs) - 1])


def _dot_above(dot: list[Contour], target: list[Contour], gap: int) -> list[Contour]:
    """Noktayi hedef konturlarin ustune, yatayda ortalanmis ve 'gap' bosluklu yerlestirir."""
    db, tb = bbox_of(dot), bbox_of(target)
    dx = ((tb[0] + tb[2]) - (db[0] + db[2])) // 2
    dy = (tb[1] - gap) - db[3]
    return [shift(c, dx, dy) for c in dot]


def square_dot(x: int, y: int, side: int) -> list[Contour]:
    """(x, y) sol-ust koseli kare nokta: 4 duz kenar (tur 0 = yatay, tur 2 = dikey; 2 bayt, 12 bit isaretli)."""
    def edge(kind: int, d: int) -> bytes:
        return (((d & 0xFFF) << 4) | kind).to_bytes(2, "little")
    e = edge(0, side) + edge(2, side) + edge(0, -side) + edge(2, -side)
    return [Contour(x, y, 4 << 1, e, e)]


# Turkce kucuk 'i' icin ayri kod noktasi. build.py Turkce kelimelerdeki 'i'yi buna cevirir,
# ingilizce kelimeler (adlar, yer adlari, cevrilmemis metin) duz 'i' olarak kalir:
#   normal yazi tipi       : TR_I = 'i' ile ayni glif      -> fark yok
#   buyuk harf yazi tipi   : 'i' = ozgun (noktasiz, ingilizce "I"), TR_I = noktali (Turkce "İ")
# TR_I_UPPER, TR_I'nin Unicode buyuk harfidir; oyun metni kendisi buyuturse 'İ' gorunsun diye.
TR_I = 0x0268          # ɨ
TR_I_UPPER = 0x0197    # Ɨ


def _alias(f: Font, code: int, src: int) -> None:
    """code'u src ile ayni glife baglar (yeni glif eklemeden)."""
    r = next(r for r in f.infos if r[0] == src)
    for q in f.infos:
        if q[0] == code:
            q[1], q[2] = r[1], r[2]
            return
    f.infos.append([code, r[1], r[2]])


def add_turkish(f: Font) -> str:
    """ı, İ, TR_I ve TR_I_UPPER gliflerini ekler (bkz. TR_I aciklamasi).
    Normal yazi tipi: ı = noktasiz i, İ = I + i'nin noktasi, TR_I = i.
    Buyuk harf / small caps yazi tipi ('i' noktasiz, 'I' gibi cizilir): ı = i, İ = I + nokta,
    TR_I = i + nokta. Nokta: yazi tipinin kendi İ'si, yoksa '.', o da uygun degilse kare."""
    codes = {r[0]: r for r in f.infos}

    def usable(c: int) -> bool:          # var VE bos degil
        return c in codes and bool(f.glyphs[codes[c][2]].contours)

    def glyph(c: int) -> Glyph:
        return f.glyphs[codes[c][2]]

    if b"Numbers" in f.name or not all(usable(ord(c)) for c in "iIaKo"):
        return "harf glifleri yok (sus/rakam yazi tipi), atlandi"
    if all(usable(c) for c in (0x131, 0x130, TR_I, TR_I_UPPER)):
        return "zaten var"
    gi, gI = glyph(ord("i")), glyph(ord("I"))
    need_dotless, need_dotted = not usable(0x131), not usable(0x130)
    sp = split_dot(gi)
    notes = []
    if sp is not None:                                      # normal yazi tipi
        body, dot = sp
        gap = bbox_of(body)[1] - bbox_of(dot)[3]
        how = "i noktasi"
        if need_dotless:
            _set_glyph(f, 0x131, codes[ord("i")][1], Glyph(bbox_of(body), list(body)))
            notes.append("ı")
        if need_dotted:
            cs = list(gI.contours) + _dot_above(dot, gI.contours, gap)
            _set_glyph(f, 0x130, codes[ord("I")][1], Glyph(bbox_of(cs), cs))
            notes.append("İ")
        _alias(f, TR_I, ord("i"))
        _alias(f, TR_I_UPPER, 0x130)
        return f"eklendi: {' '.join(notes + ['ɨ=i', 'Ɨ=İ'])} ({how})"

    # buyuk harf / small caps yazi tipi
    dot = None
    if usable(0x130):
        spD = split_dot(glyph(0x130))
        if spD is not None:
            bodyD, dot = spD
            gap = bbox_of(bodyD)[1] - bbox_of(dot)[3]
            how = "yazi tipinin İ noktasi"
    Ib0 = bbox_of(gI.contours)
    if dot is None and usable(ord(".")):
        cand = list(glyph(ord(".")).contours)
        db = bbox_of(cand)
        # bazi yazi tiplerinde (RockstarTAG) '.' bir logo/kutudur: nokta boyutunda degilse kullanma
        if db[3] - db[1] <= (Ib0[3] - Ib0[1]) * 0.35 and db[2] - db[0] <= (Ib0[2] - Ib0[0]) * 2:
            dot, gap, how = cand, max(2, (db[3] - db[1]) // 2), "'.' glifi"
    if dot is None:
        side = max(4, min(Ib0[2] - Ib0[0], (Ib0[3] - Ib0[1]) // 5))
        dot, gap, how = square_dot(0, 0, side), max(2, side // 2), "kare nokta"
    body = list(gi.contours)
    if need_dotless:
        _set_glyph(f, 0x131, codes[ord("i")][1], Glyph(bbox_of(body), body))
        notes.append("ı")
    if need_dotted:
        cs = list(gI.contours) + _dot_above(dot, gI.contours, gap)
        _set_glyph(f, 0x130, codes[ord("I")][1], Glyph(bbox_of(cs), cs))
        notes.append("İ")
    if not usable(TR_I):
        ib = bbox_of(body)
        gap_i = max(2, gap * (ib[3] - ib[1]) // max(1, Ib0[3] - Ib0[1]))   # small caps: orantili bosluk
        cs = body + _dot_above(dot, body, gap_i)
        _set_glyph(f, TR_I, codes[ord("i")][1], Glyph(bbox_of(cs), cs))
        notes.append("ɨ=i+nokta")
    _alias(f, TR_I_UPPER, 0x130)
    return f"eklendi: {' '.join(notes + ['Ɨ=İ'])} (buyuk harf yazi tipi, {how})"

# ---------------------------------------------------------------- komutlar
def fonts_in(tags: list[Tag]):
    for t in tags:
        if t.code == TAG_COMPACTED_FONT:
            yield t


def cmd_info(path: Path) -> None:
    _, tags = parse_swf(path.read_bytes())
    for t in fonts_in(tags):
        f = parse_font(t.data)
        codes = {r[0] for r in f.infos}
        has = lambda c: "+" if c in codes else "-"
        print(f"{f.font_id:3} {f.nice_name:34} glif={len(f.infos):4} "
              f"i{has(0x69)} I{has(0x49)} ş{has(0x15F)} ğ{has(0x11F)} ı{has(0x131)} İ{has(0x130)}")


def cmd_check(path: Path) -> int:
    buf = path.read_bytes()
    header, tags = parse_swf(buf)
    for t in fonts_in(tags):
        f = parse_font(t.data)
        if encode_font(f) != t.data:
            print("FARKLI:", f.nice_name)
            return 1
    if write_swf(header, tags) != buf:
        print("FARKLI: SWF yeniden yazimi")
        return 1
    print("TAMAM: ayristirma + yeniden yazma bayt-bayt ayni")
    return 0


def patch_bytes(buf: bytes, log=None) -> bytes:
    header, tags = parse_swf(buf)
    for t in fonts_in(tags):
        f = parse_font(t.data)
        msg = add_turkish(f)
        t.data = encode_font(f)
        parse_font(t.data)                      # yeniden okunabilir mi
        if log:
            log(f"{f.nice_name:34} {msg}")
    return write_swf(header, tags)


def cmd_patch(src: Path, dst: Path) -> int:
    if src.read_bytes()[:3] not in (b"GFX", b"FWS"):
        print("HATA: sikistirilmamis GFX/SWF dosyasi degil:", src)
        return 1
    dst.write_bytes(patch_bytes(src.read_bytes(), print))
    print("yazildi:", dst)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "info":
        cmd_info(Path(argv[1])); return 0
    if len(argv) == 2 and argv[0] == "check":
        return cmd_check(Path(argv[1]))
    if len(argv) == 3 and argv[0] == "patch":
        return cmd_patch(Path(argv[1]), Path(argv[2]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
