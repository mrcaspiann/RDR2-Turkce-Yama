"""Kelime bazinda Turkce / ingilizce 'i' ayrimi.

Buyuk harf (small caps) yazi tiplerinde kucuk 'i' buyuk 'I' gibi cizilir. Dogru gorunum dile baglidir:
  Turkce kelime   "Hikâye"  -> HİKÂYE
  ingilizce ad    "Schilstra", "Social Club" -> SCHILSTRA, SOCIAL CLUB
Yazi tipi bunu tek bir 'i' ile ayiramaz. Bu yuzden Turkce kelimelerdeki 'i', yamali yazi tipinde
ayri bir kod noktasina (TR_I, bkz. gfxfont.py) yazilir; ingilizce kelimeler duz 'i' kalir.
Normal yazi tiplerinde ikisi ayni gorunur.

Bir kelime INGILIZCE sayilir, eger yalnizca ASCII harflerden olusuyorsa VE
  - ayni anahtarin ingilizce kaynak metninde de geciyorsa (buyuk/kucuk harf duyarsiz), YA DA
  - ingilizce kaynagin tamaminda geciyor ama Turkce cevirilerde hic kucuk harfle yazilmiyorsa
    (ozel ad: "Saint", "Pinkerton"; Turkce "Bir", "Size", "Git" kucuk harfle de gectigi icin Turkce kalir).
Etiketlere (~...~, <...>, %s, {0}, \\n) hic dokunulmaz.
"""
from __future__ import annotations

import re

TAG_RE = re.compile(
    r"~[^~\s]*~"
    r"|%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[sdifuxXc%]"
    r"|<[^<>]+>"
    r"|\{\d+\}"
    r"|\\n"
)
WORD_RE = re.compile(r"[^\W\d_]+")
TR_I = "\u0268"           # yazi tipinde: normal -> 'i', buyuk harf yazi tipi -> noktali 'İ'
TR_I_UPPER = "\u0197"     # TR_I'nin Unicode buyuk harfi; yazi tipinde 'İ'


def en_words(en: str) -> set[str]:
    return {w.lower() for w in WORD_RE.findall(TAG_RE.sub(" ", en)) if w.isascii()}


class Vocab:
    """global_en: ingilizce kaynaktaki tum kelimeler; tr_lower: cevirilerde kucuk harfle gecen kelimeler;
    tr_own: ingilizce karsiliginda GECMEDEN en az 2 ceviride kucuk harfle kullanilan kelimeler
    (Turkce "in", "it", "risk", "ideal" gibi iki dilde de var olan kelimeler)."""
    def __init__(self, global_en: set[str], tr_lower: set[str], tr_own: set[str]):
        self.global_en, self.tr_lower, self.tr_own = global_en, tr_lower, tr_own


def turkish_vocab(pairs) -> Vocab:
    g: set[str] = set()
    low: set[str] = set()
    own: dict[str, int] = {}
    for tr, en in pairs:
        enw = en_words(en)
        g |= enw
        for w in WORD_RE.findall(TAG_RE.sub(" ", tr)):
            if w.islower():
                low.add(w)
                if w not in enw:
                    own[w] = own.get(w, 0) + 1
    return Vocab(g, low, {w for w, n in own.items() if n >= 2})


APOS = "'\u2019"


def _map_words(text: str, fn) -> str:
    """fn(kelime, ek_mi): ek_mi = kesme isaretinden sonra gelen Turkce ek (Valentine'in, Dutch'i)."""
    def seg(s: str) -> str:
        return WORD_RE.sub(lambda w: fn(w.group(), w.start() >= 2 and s[w.start() - 1] in APOS
                                        and s[w.start() - 2].isalpha()), s)
    out, pos = [], 0
    for m in TAG_RE.finditer(text):
        out.append(seg(text[pos:m.start()]))
        out.append(m.group())
        pos = m.end()
    out.append(seg(text[pos:]))
    return "".join(out)


def is_english(word: str, enw: set[str], vocab: Vocab) -> bool:
    if not word.isascii():
        return False
    lw = word.lower()
    if word.islower() and (len(word) == 1 or lw in vocab.tr_own):
        return False                      # tek harf (kekeleme "i-i-işbu") ya da Turkcede de kullanilan kelime
    return lw in enw or (lw in vocab.global_en and lw not in vocab.tr_lower)


def mark_turkish_i(tr: str, en: str, vocab: Vocab) -> str:
    """Turkce kelimelerdeki 'i' -> TR_I. Ingilizce kelimeler ve etiketler aynen kalir."""
    enw = en_words(en)
    return _map_words(tr, lambda w, suffix: w if not suffix and is_english(w, enw, vocab)
                      else w.replace("i", TR_I))


def upper_words(tr: str, en: str, vocab: Vocab) -> str:
    """Kelime bazinda buyuk harf: Turkce kelime i->İ, ı->I; ingilizce kelime normal (i->I)."""
    enw = en_words(en)

    def up(w: str, suffix: bool) -> str:
        if not suffix and is_english(w, enw, vocab):
            return w.upper()
        return w.replace("i", "İ").replace("ı", "I").upper()
    return _map_words(tr, up)


def plain(text: str) -> str:
    """TR_I isaretlerini geri al (testler / yazi tipi kurulu degilken)."""
    return text.replace(TR_I, "i").replace(TR_I_UPPER, "İ")
