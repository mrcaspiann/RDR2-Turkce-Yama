# Red Dead Redemption 2 – Türkçe Yama

Red Dead Redemption 2 Hikâye Modu için Türkçe yama. Menüler, altyazılar, görevler, HUD ve ipuçları Türkçe. Adım adım kurulum, kolay kaldırma.

**Hazırlayan:** [Mr. Caspian](https://steamcommunity.com/id/MrCaspian/) · **Steam rehberi:** [aç](https://steamcommunity.com/sharedfiles/filedetails/?id=3862503227)

## Yama Hakkında

Arthur Morgan'ın hikâyesini artık Türkçe yaşayın! Bu yama oyunun **İngilizce** dilinin yerine geçer ve **Hikâye Modu**'nu Türkçe yapar.

### ÖNEMLİ: Red Dead Online

**Bu yama yalnızca Hikâye Modu içindir.** Red Dead Online'a girmeden önce mutlaka **Kapat.bat** çalıştırın. Online'da mod yükleyici veya değiştirilmiş dosya kullanmak **hesabınızın engellenmesine** yol açabilir. Hikâye Modu'na dönünce **Ac.bat** yamayı yeniden açar.

### Neler Türkçe?

- Ana menü, ayarlar ve duraklatma menüsü
- Ara sahne ve oyun içi diyalog altyazıları
- Görevler, hedefler, HUD ve ipuçları
- Günlük, ansiklopedi, kataloglar ve eşya açıklamaları
- Yükleme ekranı yazıları

### Özellikler

- ~191.000 benzersiz metin çevrildi (oyundaki satırların %95'i). Kalanların çoğu çevrilmesi gerekmeyen özel adlar.
- Oyunda bulunmayan **ı** ve **İ** harfleri yazı tiplerine eklenir (Kurulum, 4. adım).
- Büyük harfli yazılarda Türkçe kelimeler "İ", İngilizce adlar "I" ile görünür: HİKÂYE, ama SOCIAL CLUB.
- Oyunun kendi dosyalarını değiştirmez.
- Kayıt dosyalarına (save) dokunmaz, istediğiniz zaman kaldırılabilir.

*Not: Seslendirme İngilizcedir. Açılıştaki yazılar ve bölüm başlıkları videoya gömülü olduğu için İngilizce kalır.*

## İndirme

**[► Türkçe Yamayı İndir (GitHub)](https://github.com/mrcaspiann/RDR2-Turkce-Yama/releases/latest)**

Açılan sayfada **Assets** kısmındaki **RDR2-Turkce-Yama-v1.0.zip** dosyasına tıklayın (yaklaşık 5 MB).

**Ayrıca gerekenler** (başkalarının programları olduğu için pakette yoktur):

- [ScriptHookRDR2](https://www.dev-c.com/rdr2/scripthookrdr2/) (zorunlu)
- [Lenny's Mod Loader RDR](https://www.rdr2mods.com/downloads/rdr2/tools/76-lennys-mod-loader-rdr/) (zorunlu)
- [OpenIV](https://openiv.com) (isteğe bağlı, yalnızca ı ve İ harfleri için)

## Kurulum

*Oyun klasörü: Steam > Red Dead Redemption 2 > sağ tık > Yönet > Yerel dosyalara göz at. RDR2.exe dosyasının bulunduğu klasördür.*

### 1. ScriptHookRDR2

Zip içindeki **bin** klasöründen **dinput8.dll** ve **ScriptHookRDR2.dll** dosyalarını oyun klasörüne kopyalayın.

### 2. Lenny's Mod Loader

Zip içindeki **ModLoader** klasörünün **içindekileri** (klasörün kendisini değil) oyun klasörüne kopyalayın. **vfs.asi** dosyası RDR2.exe'nin yanında olmalı.

### 3. Türkçe Yama

1. Oyunu kapatın.
2. İndirdiğiniz zip dosyasını herhangi bir klasöre çıkarın.
3. **Kur.bat** dosyasına çift tıklayın. Oyun klasörü otomatik bulunur.
4. "Türkçe yama kuruldu." yazısını görünce pencereyi kapatın.
5. Oyunda dil **English** olarak kalmalı (yama İngilizcenin yerine geçer).

Yama bu hâliyle çalışır, ama ı ve İ yerine i ve I görünür ("Kapalı" yerine "Kapali").

### 4. Tam Türkçe harfler: ı ve İ (önerilir)

Bu harfler oyunun yazı tipinde yok. Telif nedeniyle oyunun yazı tipi dosyasını paylaşmıyoruz; dosyayı kendi oyununuzdan çıkarırsınız, gerisini Kur.bat yapar.

1. OpenIV'i açın ve Red Dead Redemption 2'yi seçin.
2. Şu yolu açın: **update_4.rpf > x64 > patch > data > cdimages > scaleform_frontend.rpf**
3. **font_lib_efigs.gfx** dosyasına sağ tıklayıp **Export** seçin ve Kur.bat'ın yanına kaydedin.
4. **Kur.bat** dosyasını yeniden çalıştırın.

**Oyun klasörü bulunamazsa:** Kur.bat klasörün yolunu sorar, yolu yapıştırın.

## Kaldırma

**Kaldir.bat** dosyasını çalıştırın. Oyun İngilizceye döner.

ScriptHookRDR2 ve Lenny's Mod Loader yerinde kalır, çünkü başka modlarınız kullanıyor olabilir. Online oynayacaksanız ayrıca **Kapat.bat** çalıştırın.

## Sık Sorulan Sorular

**Oyun hâlâ İngilizce.**  
Oyun dilinin English olduğunu ve dinput8.dll, ScriptHookRDR2.dll, vfs.asi dosyalarının RDR2.exe'nin yanında bulunduğunu kontrol edin. Daha önce Kapat.bat çalıştırdıysanız Ac.bat çalıştırın.

**Oyun güncellendi, açılmıyor veya İngilizce oldu.**  
Önce ScriptHookRDR2 ve Lenny's Mod Loader'ın yeni sürümlerini kurun.

**"Hazırlandığı sürümle aynı değil" uyarısı alıyorum.**  
OpenIV'de doğru dosyayı çıkardığınızdan emin olun (update_4.rpf içindeki). Yama 1491.50 sürümüyle denendi.

**Kur.bat "Gerekli mod yükleyicisi eksik" diyor.**  
Eksik dosyanın adını ve nereden indirileceğini kendisi yazar. Kurulumun 1. ve 2. adımlarını tamamlayıp Kur.bat'ı yeniden çalıştırın.

**Yazılarda ı ve İ yok.**  
Kurulumun 4. adımını yapın.

**Kur.bat hata veriyor.**  
Sağ tıklayıp "Yönetici olarak çalıştır" deneyin.

**Antivirüs uyarı veriyor.**  
Kur.bat kısa bir PowerShell betiğini çalıştırır, Not Defteri ile okuyabilirsiniz.

**Kayıtlarım silinir mi?**  
Hayır. Yama kayıt dosyalarına dokunmaz.

**Oyunun tamamı test edildi mi?**  
Hayır, her bölüm baştan sona denetlenmedi. Gördüğünüz hataları bildirin.

**Çeviri hatası buldum.**  
Steam rehberinin yorumlarına veya GitHub'da [Issues](https://github.com/mrcaspiann/RDR2-Turkce-Yama/issues) bölümüne yazın. Ekran görüntüsü ve oyunun neresinde olduğunu eklerseniz çok yardımcı olur.

## Eklenen dosyalar

| Dosya | İçerik |
|---|---|
| `lml\turkce_yama\install.xml` | LML mod tanımı |
| `lml\turkce_yama\strings_tr.gxt2` | Türkçe metinler |
| `lml\turkce_yama\font_lib_efigs.gfx` | Sizin dosyanızdan üretilen yazı tipi (4. adım yapıldıysa) |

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

## Teşekkürler

Yamayı beğendiyseniz Steam rehberine **puan vermeyi** ve **favorilere eklemeyi** unutmayın.

**Diğer Türkçe yamalarım:**

- [Blacksad: Under the Skin](https://steamcommunity.com/sharedfiles/filedetails/?id=3847568894)
- [SteamWorld Quest](https://steamcommunity.com/sharedfiles/filedetails/?id=3862697489)
- [Mafia: Definitive Edition](https://steamcommunity.com/sharedfiles/filedetails/?id=3852054131)
- [The Thaumaturge](https://steamcommunity.com/sharedfiles/filedetails/?id=3863766376)

*Bu yama gayriresmî ve ücretsiz bir hayran çalışmasıdır. Rockstar Games / Take-Two Interactive ile bağlantısı yoktur. Bütün haklar sahiplerine aittir. Oyunun yasal bir kopyası gerekir.*
