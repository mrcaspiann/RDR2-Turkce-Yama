# Red Dead Redemption 2 – Türkçe Yama (Hikâye Modu)

Red Dead Redemption 2 (PC) için gayriresmî Türkçe yama. Yama oyunun **İngilizce** dilinin yerine geçer. Oyunun kendi dosyalarını **değiştirmez**: metinler Lenny's Mod Loader (LML) ile oyun çalışırken yüklenir.

> ⚠️ **Yalnızca Hikâye Modu içindir.** Red Dead Online'a girmeden önce `Kapat.bat` çalıştırın. Online'da mod yükleyici veya değiştirilmiş dosya kullanmak hesabınızın engellenmesine yol açabilir.

**Neler Türkçe:**
- Menüler, ayarlar ve yükleme ekranı yazıları
- Görevler ve hedefler, HUD ve ipuçları
- Ara sahne ve oyun içi altyazılar
- Günlük, ansiklopedi, kataloglar ve eşya açıklamaları

Yazı tiplerine oyunda bulunmayan `ı` ve `İ` harfleri eklenebilir (aşağıda 4. adım).

İstatistik: 191 479 benzersiz metin, oyundaki 256 890 satırın 244 779'u. Kalan satırların çoğu özel ad gibi çevrilmesi gerekmeyen metinlerdir.

## Kurulum (oyuncular için)

1. **Mod yükleyiciyi kurun.** Bunlar başkalarının programlarıdır, bu yüzden pakette yoktur:
   - [ScriptHookRDR2](http://www.dev-c.com/rdr2/scripthookrdr2/): arşivdeki `bin\dinput8.dll` ve `bin\ScriptHookRDR2.dll` dosyalarını oyun klasörüne (`RDR2.exe` yanına) kopyalayın.
   - [Lenny's Mod Loader RDR](https://www.rdr2mods.com) (Downloads › Tools): arşivdeki `ModLoader` klasörünün **içindekileri** oyun klasörüne kopyalayın.
2. [Releases](../../releases) sayfasından `RDR2-Turkce-Yama-vX.Y.zip` dosyasını indirin ve herhangi bir klasöre çıkarın.
3. `Kur.bat` dosyasını çalıştırın. Oyun klasörünü kendisi bulur, bulamazsa yolunu sorar.
4. **Tam Türkçe harfler için yazı tipi (önerilir).** Bu adım yapılmazsa yama çalışır, ancak `ı/İ` yerine `i/I` görünür ("Kapalı" yerine "Kapali").
   - [OpenIV](https://openiv.com) ile *Red Dead Redemption 2* klasörünü açın.
   - `update_4.rpf\x64\patch\data\cdimages\scaleform_frontend.rpf` içindeki `font_lib_efigs.gfx` dosyasını **Export** ile `Kur.bat`'ın yanına çıkarın.
   - `Kur.bat`'ı yeniden çalıştırın. Türkçe harfleri dosyaya kendisi ekler.
5. Oyunda dil **English** olarak kalmalıdır.

**Açma ve kapatma:** Online'dan önce `Kapat.bat`, Hikâye Modu'na dönünce `Ac.bat`. Kapalıyken diğer LML/ASI modları da yüklenmez.

**Kaldırma:** `Kaldir.bat`. ScriptHookRDR2 ve LML yerinde kalır, çünkü başka modlar kullanıyor olabilir.

**Oyun güncellenirse:** Genellikle yalnızca ScriptHookRDR2 ve LML'in yeni sürümü gerekir. Yeni eklenen metinler İngilizce görünür.

> Yama kayıt dosyalarına (save) dokunmaz.

## Eklenen dosyalar

| Dosya | İçerik |
|---|---|
| `lml\turkce_yama\install.xml` | LML mod tanımı |
| `lml\turkce_yama\strings_tr.gxt2` | Türkçe metinler |
| `lml\turkce_yama\font_lib_efigs.gfx` | Sizin dosyanızdan üretilen yazı tipi (4. adım yapıldıysa) |

## Bilinen sınırlamalar

- Açılıştaki el yazısı ekranlar ve bölüm başlıkları **video** içine gömülüdür, İngilizce kalır. Altyazıları Türkçedir.
- Seslendirme İngilizcedir.
- Büyük harfli yazı tiplerinde Türkçe kelimeler `İ`, İngilizce adlar `I` ile çizilir (HİKÂYE, SOCIAL CLUB). Kelimenin dili otomatik belirlenir, nadiren yanılabilir.
- Oyunun tamamı baştan sona oynanarak denetlenmemiştir. Gördüğünüz hataları bildirin.

## Yamayı kaynaktan derlemek (geliştiriciler için)

Bu repo oyun dosyası ve İngilizce metin içermez. Yama, sizin kendi oyununuzdan çıkardığınız kaynakla derlenir.

Gerekenler: Windows, Python 3.10+, OpenIV.

1. Repoyu oyun klasörüne `_tr_patch` adıyla koyun.
2. OpenIV › `update_3.rpf\x64\data\lang\american_rel.rpf` › tümünü seçin › **Export to Text (.txt)** › `_tr_patch\source_en\`.
3. Derleyin ve test edin:

```
cd _tr_patch
py -I tools\build.py --charset
py -I tools\build.py
py -I tools\test_roundtrip.py
```

Çıktı `lml\turkce_yama\strings_tr.gxt2` dosyasıdır. Seçenekler:
- `--only-translated`: çevrilmemiş satırları yazmaz. Yayımlanan paket böyle üretilir.
- `--no-dotted`: yamalı yazı tipi olmadan kullanım için `ı → i`, `İ → I` yapar.

Yazı tipi için özgün dosyayı `backup\fonts\` içine çıkarın:

```
py -I tools\gfxfont.py check backup\fonts\font_lib_efigs.gfx
py -I tools\gfxfont.py patch backup\fonts\font_lib_efigs.gfx ..\lml\turkce_yama\font_lib_efigs.gfx
py -I tools\make_delta.py backup\fonts\font_lib_efigs.gfx kurulum\font_fark.bin
```

### Klasörler
- `ceviri/*.tr.tsv`: çeviriler (`0xHASH<TAB>Türkçe`). `ceviri/index.tsv`: aynı metni paylaşan hash'ler.
- `STYLE.md`: çeviri üslup rehberi ve terimler.
- `tools/build.py`, `tools/rdrtext.py`: metin okuma ve derleme.
- `tools/trletters.py`: kelime bazında Türkçe/İngilizce `i` ayrımı.
- `tools/gfxfont.py`: Scaleform yazı tiplerine glif ekleme. `tools/make_delta.py`: fark dosyası üretme.
- `tools/validate.py`, `tools/check_tags.py`, `tools/make_batches.py`: etiket denetimi ve çeviri partileri.
- `tools/test_roundtrip.py`: bayt-bayt geri dönüş testleri.
- `kurulum/`: `Kur.bat`, `Kaldir.bat`, `Kapat.bat`, `Ac.bat`.

### Teknik notlar
- **Metin anahtarları:** `strings_tr.gxt2` yalnızca `0xHASH = metin` satırları içerir. LML etiket adlarını her zaman doğru hash'lemez.
- **Yazı tipi:** `font_lib_efigs.gfx`, DefineCompactedFont (tag 1005) kullanan bir Scaleform dosyasıdır. LML'de `<StreamingFile>` ile yüklenir; `FileReplacement` bu dosyada işe yaramadı.
- **`font_fark.bin`:** yalnızca eklenen baytları (yaklaşık 1 KB) ve kopyalama komutlarını içerir. Özgün dosya olmadan işe yaramaz. Kurulum hem özgün dosyanın hem sonucun SHA-256 değerini doğrular.
- **Türkçe i sorunu:** Bazı yazı tipleri küçük `i` harfini `I` gibi çizer. Bu yüzden Türkçe kelimelerdeki `i`, ayrı bir harfle (U+0268) yazılır. Normal yazı tiplerinde `i`, büyük harfli olanlarda `İ` görünür.
- **Yer tutucular olduğu gibi kalmalıdır:** `~INPUT_…~`, `~z~`, `%s`, `<font …>`, `{0}`.

## Katkı
Hata veya çeviri önerisi için Issue açın. Mümkünse ekran görüntüsü ve geçtiği yeri (görev adı) ekleyin.

## Yasal
Gayriresmî hayran çalışmasıdır. Rockstar Games / Take-Two Interactive ile bağlantısı yoktur. Red Dead Redemption 2 ve ilgili markalar sahiplerine aittir. Bu repo ve paket oyunun özgün dosyalarını, ScriptHookRDR2'yi veya LML'i içermez. Çeviriler özgün oyun metinlerine dayanır ve o metinlerin hakları sahiplerine aittir. Oyunu yasal olarak satın almış olmanız gerekir.
