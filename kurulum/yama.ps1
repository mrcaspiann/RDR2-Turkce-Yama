# RDR2 Türkçe Yama - kurulum / kaldırma / açma / kapatma
# Kur.bat, Kaldir.bat, Kapat.bat ve Ac.bat bu dosyayı çağırır.
# Oyunun .rpf arşivlerine ve kayıt (save) dosyalarına dokunmaz.
param(
    [ValidateSet('Kur', 'Kaldir', 'Kapat', 'Ac')][string]$Islem = 'Kur',
    [string]$Oyun
)
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

function Find-Game {
    # 1) Bu klasör ya da üst klasörleri
    $d = $here
    while ($d) {
        if (Test-Path -LiteralPath (Join-Path $d 'RDR2.exe')) { return $d }
        $d = Split-Path -Parent $d
    }
    # 2) Steam kütüphaneleri
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    if ($steam) {
        $libs = @($steam)
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            $libs += [regex]::Matches([IO.File]::ReadAllText($vdf), '"path"\s+"([^"]+)"') |
                ForEach-Object { $_.Groups[1].Value -replace '\\\\', '\' }
        }
        foreach ($l in $libs) {
            $g = "$l\steamapps\common\Red Dead Redemption 2"
            if (Test-Path -LiteralPath "$g\RDR2.exe") { return ($g -replace '/', '\') }
        }
    }
    # 3) Rockstar Games Launcher
    $r = (Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Rockstar Games\Red Dead Redemption 2' -ErrorAction SilentlyContinue).InstallFolder
    if ($r -and (Test-Path -LiteralPath (Join-Path $r 'RDR2.exe'))) { return $r }
    # 4) Sor
    Write-Host 'Oyun klasörü bulunamadı.' -ForegroundColor Yellow
    return (Read-Host 'RDR2.exe dosyasının bulunduğu klasörün yolunu yapıştırın').Trim('" ')
}

function Get-Sha([byte[]]$b) { [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($b)) -replace '-' }

# Oyuncunun kendi oyunundan çıkardığı özgün yazı tipine fark dosyasını uygular (biçim: tools/make_delta.py).
# Dönüş: yamalı baytlar ya da $null (dosya bu yamanın hazırlandığı sürüm değil).
function Get-PatchedFont([string]$gfx, [string]$fark) {
    [byte[]]$a = [IO.File]::ReadAllBytes($gfx)
    [byte[]]$d = [IO.File]::ReadAllBytes($fark)
    $shaA = [BitConverter]::ToString($d, 4, 32) -replace '-'
    $shaB = [BitConverter]::ToString($d, 36, 32) -replace '-'
    $h = Get-Sha $a
    if ($h -eq $shaB) { return ,$a }              # zaten yamalı
    if ($h -ne $shaA) { return $null }
    $out = New-Object IO.MemoryStream
    $p = 72
    for ($i = [BitConverter]::ToUInt32($d, 68); $i -gt 0; $i--) {
        if ($d[$p] -eq 0) {
            $out.Write($a, [BitConverter]::ToUInt32($d, $p + 1), [BitConverter]::ToUInt32($d, $p + 5)); $p += 9
        } else {
            $n = [BitConverter]::ToUInt32($d, $p + 1); $out.Write($d, $p + 5, $n); $p += 5 + $n
        }
    }
    [byte[]]$b = $out.ToArray()
    if ((Get-Sha $b) -ne $shaB) { throw 'Yazı tipi yaması doğrulanamadı (font_fark.bin bozuk olabilir).' }
    return ,$b
}

try {
    if (-not $Oyun) { $Oyun = Find-Game }
    if (-not $Oyun -or -not (Test-Path -LiteralPath (Join-Path $Oyun 'RDR2.exe'))) { throw "RDR2.exe bulunamadı: $Oyun" }
    Write-Host "Oyun klasörü: $Oyun"
    if (Get-Process -Name RDR2 -ErrorAction SilentlyContinue) { throw 'Oyun çalışıyor. Önce RDR2''yi kapatın.' }

    $mod = Join-Path $Oyun 'lml\turkce_yama'
    $loader = 'dinput8.dll', 'vfs.asi'          # ScriptHookRDR2'nin ASI yükleyicisi + LML

    switch ($Islem) {
        'Kur' {
            $eksik = @()
            foreach ($f in 'dinput8.dll', 'ScriptHookRDR2.dll') {
                if (-not (Test-Path -LiteralPath "$Oyun\$f") -and -not (Test-Path -LiteralPath "$Oyun\$f.trkapali")) {
                    $eksik += "$f  ->  ScriptHookRDR2: http://www.dev-c.com/rdr2/scripthookrdr2/"
                }
            }
            if (-not (Test-Path -LiteralPath "$Oyun\vfs.asi") -and -not (Test-Path -LiteralPath "$Oyun\vfs.asi.trkapali")) {
                $eksik += "vfs.asi  ->  Lenny's Mod Loader RDR: https://www.rdr2mods.com (Downloads > Tools)"
            }
            if ($eksik) {
                Write-Host "`nÖnce şu dosyalar oyun klasöründe olmalı:" -ForegroundColor Yellow
                $eksik | ForEach-Object { Write-Host "  - $_" }
                throw 'Gerekli mod yükleyicisi eksik. Kurup Kur.bat''ı yeniden çalıştırın.'
            }
            $src = Join-Path $here 'dosyalar'
            if (-not (Test-Path -LiteralPath "$src\strings_tr.gxt2")) { throw 'dosyalar\strings_tr.gxt2 yok. Zip''i tamamen çıkarın.' }
            New-Item -ItemType Directory -Force $mod | Out-Null

            # Yazı tipi: önce Kur.bat'ın yanındaki dosya, yoksa daha önce kurulmuş olan
            $font = $false
            foreach ($g in "$here\font_lib_efigs.gfx", "$mod\font_lib_efigs.gfx") {
                if ($font -or -not (Test-Path -LiteralPath $g)) { continue }
                $b = Get-PatchedFont $g "$here\font_fark.bin"
                if ($b) { [IO.File]::WriteAllBytes("$mod\font_lib_efigs.gfx", $b); $font = $true }
                else { Write-Host "UYARI: $g bu yamanın hazırlandığı sürümle aynı değil, kullanılmadı." -ForegroundColor Yellow }
            }
            if ($font) { Copy-Item -LiteralPath "$src\strings_tr.gxt2" "$mod\strings_tr.gxt2" -Force }
            else {
                # Yazı tipi yoksa oyunda bulunmayan harfleri i/I yap (build.py --no-dotted ile aynı sonuç)
                $t = [IO.File]::ReadAllText("$src\strings_tr.gxt2")
                $t = $t.Replace([string][char]0x268, 'i').Replace([string][char]0x197, 'I').Replace([string][char]0x131, 'i').Replace([string][char]0x130, 'I')
                [IO.File]::WriteAllText("$mod\strings_tr.gxt2", $t, (New-Object Text.UTF8Encoding $false))
            }
            $fontXml = if ($font) { "`r`n        <Resource>`r`n            <StreamingFile>font_lib_efigs.gfx</StreamingFile>`r`n        </Resource>" } else { '' }
            $xml = "<EasyInstall>`r`n    <Name>RDR2 Turkce Yama</Name>`r`n    <Author>mrcaspiann</Author>`r`n    <Version>1.0.0</Version>`r`n    <Link>https://github.com/mrcaspiann/RDR2-Turkce-Yama</Link>`r`n    <Metadata>`r`n    </Metadata>`r`n    <Resources>`r`n        <Resource>`r`n            <DataFile>strings_tr.gxt2</DataFile>`r`n        </Resource>$fontXml`r`n    </Resources>`r`n</EasyInstall>`r`n"
            [IO.File]::WriteAllText("$mod\install.xml", $xml, (New-Object Text.UTF8Encoding $false))

            Write-Host "`nTürkçe yama kuruldu." -ForegroundColor Green
            if (-not $font) { Write-Host 'Not: yazı tipi adımı yapılmadı; ı/İ yerine i/I görünür ("Kapali"). Tam Türkçe harfler için OKU-BENI.txt, 3. adım.' -ForegroundColor Yellow }
            if ($loader | Where-Object { Test-Path -LiteralPath "$Oyun\$_.trkapali" }) { Write-Host 'Yama şu an KAPALI. Açmak için Ac.bat çalıştırın.' -ForegroundColor Yellow }
            Write-Host 'Oyun dili English kalmalı. Red Dead Online''a girmeden önce Kapat.bat çalıştırın!' -ForegroundColor Yellow
        }
        'Kaldir' {
            if (Test-Path -LiteralPath $mod) {
                foreach ($f in 'install.xml', 'strings_tr.gxt2', 'font_lib_efigs.gfx') {
                    if (Test-Path -LiteralPath "$mod\$f") { Remove-Item -LiteralPath "$mod\$f" -Force }
                }
                if (-not (Get-ChildItem -LiteralPath $mod -Force)) { Remove-Item -LiteralPath $mod }
                Write-Host 'Türkçe yama kaldırıldı.' -ForegroundColor Green
            } else { Write-Host 'Yama zaten kurulu değil.' }
            Write-Host 'ScriptHookRDR2 ve LML yerinde bırakıldı (başka modlar kullanıyor olabilir).'
            Write-Host 'Online oynayacaksanız Kapat.bat ile onları da kapatın.' -ForegroundColor Yellow
        }
        'Kapat' {
            foreach ($f in $loader) {
                if (Test-Path -LiteralPath "$Oyun\$f") { Move-Item -LiteralPath "$Oyun\$f" "$Oyun\$f.trkapali" -Force; Write-Host "  kapatıldı: $f" }
            }
            Write-Host 'Mod yükleyici KAPALI: oyun orijinal hâliyle açılır (tüm LML/ASI modları dahil).' -ForegroundColor Green
        }
        'Ac' {
            foreach ($f in $loader) {
                if (Test-Path -LiteralPath "$Oyun\$f.trkapali") {
                    if (Test-Path -LiteralPath "$Oyun\$f") { Write-Host "  zaten açık: $f" }
                    else { Move-Item -LiteralPath "$Oyun\$f.trkapali" "$Oyun\$f"; Write-Host "  açıldı: $f" }
                }
            }
            Write-Host 'Yama AÇIK. Bu hâldeyken Red Dead Online''a GİRMEYİN.' -ForegroundColor Yellow
        }
    }
} catch {
    Write-Host "`nHATA: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception -is [UnauthorizedAccessException]) { Write-Host 'Dosyaya sağ tıklayıp "Yönetici olarak çalıştır" ile deneyin.' }
    exit 1
}
