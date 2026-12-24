"""Round-trip ve kenar durum testleri.

Kullanim: python -I tools/test_roundtrip.py
1) build.py --identity ile uretilen dosya geri okundugunda kaynakla BIREBIR ayni olmali
   (her hash, her karakter, bas/son bosluklar, TAB'lar, son satir dahil).
2) Kaynak dosyalardaki '=' iceren her satir parse ediliyor mu (kayip satir yok).
3) Paket kacirma/geri alma (\\t, \\\\) ve Turkce buyutme birim testleri.
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build  # noqa: E402
from make_batches import escape  # noqa: E402
from rdrtext import LINE_RE, load_all, read_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
fails = 0


def check(cond: bool, msg: str) -> None:
    global fails
    if not cond:
        fails += 1
        print("FAIL:", msg)


# --- 3) birim testleri
for s in ["a\tb", "back\\slash", "\\t literal", "", "x\\", "\t\t"]:
    check(build.unescape(escape(s)) == s, f"escape round-trip {s!r}")
check(build.tr_upper("istanbul ılık") == "İSTANBUL ILIK", "tr_upper i/ı")
check(build.tr_upper("~INPUT_JUMP~ ile zıpla") == "~INPUT_JUMP~ İLE ZIPLA", "tr_upper etiket korunur")
check(build.tr_upper("<font color='#fff'>bir</font>") == "<font color='#fff'>BİR</font>", "tr_upper html")
check(build.keep_edges("  Hello ", "Merhaba") == "  Merhaba ", "keep_edges")

# --- 2) parse kaybi yok
lost = 0
for f in sorted((ROOT / "source_en").glob("*.txt")):
    for line in read_text(f).splitlines():
        if line.strip() and not LINE_RE.match(line):
            lost += 1
            if lost <= 5:
                print("  parse edilemeyen:", f.name, repr(line[:80]))
check(lost == 0, f"{lost} satir parse edilemedi")

# --- 1) identity build -> geri oku -> kaynakla karsilastir
src: dict[int, str] = {}
for rows in load_all(ROOT / "source_en").values():
    for _k, h, t in rows:
        src.setdefault(h, t)
with tempfile.TemporaryDirectory() as d:
    out = Path(d) / "id.gxt2"
    build.main(["--identity", "--out", str(out)])
    raw = out.read_bytes()
    check(raw.endswith(b"\r\n"), "dosya CRLF ile bitmeli (son satir)")
    check(not raw.startswith(b"\xef\xbb\xbf"), "BOM olmamali")
    back: dict[int, str] = {}
    for line in raw.decode("utf-8").split("\r\n"):
        m = re.match(r"^0x([0-9A-F]{8}) = (.*)$", line, re.S)
        if m:
            back[int(m.group(1), 16)] = m.group(2)
    check(len(back) == len(src), f"satir sayisi {len(back)} != {len(src)}")
    diff = [h for h in src if back.get(h) != src[h]]
    check(not diff, f"{len(diff)} metin farkli, ornek: {[hex(h) for h in diff[:5]]}")
    last_h = list(src)[-1]
    check(back.get(last_h) == src[last_h], "son giris korunmali")

# --- 2) kelime bazinda Turkce i: ornekler + etiketler asla degismez + geri alinabilir
import trletters as TL  # noqa: E402
voc = TL.Vocab({"saint", "denis", "micah", "in", "social", "club"}, {"bir", "in", "git"}, {"in"})
cases = [
    ("Saint Denis'e git, Micah'i bul.", "Go to Saint Denis, find Micah.",
     "Saint Denis'e g\u0268t, Micah'\u0268 bul."),
    ("Aşağı in ~INPUT_JUMP~ <font face='$title'>bilgi</font> %i {0}", "Get in ~INPUT_JUMP~",
     "Aşağı \u0268n ~INPUT_JUMP~ <font face='$title'>b\u0268lg\u0268</font> %i {0}"),
    ("Social Club", "Social Club", "Social Club"),
]
for tr_s, en_s, want in cases:
    got = TL.mark_turkish_i(tr_s, en_s, voc)
    check(got == want, f"mark_turkish_i({tr_s!r}) = {got!r}, beklenen {want!r}")
    check(TL.plain(got) == tr_s, f"plain(mark) geri donmuyor: {tr_s!r}")
check(TL.upper_words("Hikâye Social Club'ı", "Story Social Club", voc) == "HİKÂYE SOCIAL CLUB'I",
      "upper_words kelime bazinda buyutmuyor")
out_file = build.DEFAULT_OUT
if out_file.exists():
    bad = 0
    src_map = {h: t for rows in load_all(ROOT / "source_en").values() for _k, h, t in rows}
    for line in out_file.read_text(encoding="utf-8").split("\r\n"):
        m = re.match(r"^0x([0-9A-F]{8}) = (.*)$", line, re.S)
        if m and TL.TR_I in m.group(2):
            if TL.TAG_RE.findall(m.group(2)) != TL.TAG_RE.findall(TL.plain(m.group(2))):
                bad += 1
    check(bad == 0, f"{bad} satirda TR_I bir etiketin icine girmis")

# --- 3) yazi tipi araci: ozgun gfx (varsa) -> ayristir/yeniden yaz = ayni; patch -> ı/İ var; tekrar patch = ayni
import gfxfont  # noqa: E402
for gfx in sorted((ROOT / "backup" / "fonts").glob("*.gfx")):
    buf = gfx.read_bytes()
    hdr, tags = gfxfont.parse_swf(buf)
    for t in gfxfont.fonts_in(tags):
        t.data = gfxfont.encode_font(gfxfont.parse_font(t.data))
    check(gfxfont.write_swf(hdr, tags) == buf, f"{gfx.name}: yeniden yazma bayt-bayt ayni degil")
    patched = gfxfont.patch_bytes(buf)
    _, ptags = gfxfont.parse_swf(patched)
    for t in gfxfont.fonts_in(ptags):
        f = gfxfont.parse_font(t.data)
        codes = {r[0]: f.glyphs[r[2]] for r in f.infos}
        if b"Numbers" in f.name:
            continue
        for c in (0x131, 0x130, gfxfont.TR_I, gfxfont.TR_I_UPPER):
            check(c in codes and codes[c].contours, f"{gfx.name}/{f.nice_name}: U+{c:04X} eksik")
    check(gfxfont.patch_bytes(patched) == patched, f"{gfx.name}: ikinci patch dosyayi degistirdi")
    print(f"  yazi tipi testi: {gfx.name} tamam")

print("TUM TESTLER GECTI" if not fails else f"{fails} TEST BASARISIZ")
sys.exit(1 if fails else 0)
