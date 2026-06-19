@echo off
title HODEX AI - Sistem Kaldirma / Temizleme
color 0C

echo ==================================================================
echo              HODEX AI - KALDIRMA VE TEMIZLEME PROTOKOLU
echo ==================================================================
echo.
echo Bu islem, HODEX AI isleyisi icin kurulan tum bagimliliklari, sanal ortami (venv)
echo ve gecici onbellek dosyalarini bilgisayarinizdan silecektir.
echo.
echo Dikkat: Sahsi hafiza veritabaniniz (hodex_memory.db), ayarlar (config.json)
echo ve hazirladiginiz PDF raporlari (Hazirlanan_PDFler) varsayilan olarak KORUNACAKTIR.
echo.

set /p confirm="Temizleme islemine devam etmek istiyor musunuz? (E/H): "
if /i "%confirm%" neq "e" (
    echo Islemler iptal edildi.
    pause
    exit /b
)

echo.
echo [1/3] Sanal Ortam (venv) Klasoru Siliniyor...
if exist "venv" (
    rmdir /s /q venv
    echo Sanal ortam basariyla temizlendi.
) else (
    echo venv klasoru zaten bulunamadi.
)

echo.
echo [2/3] Python Onbellekleri Temizleniyor...
if exist "__pycache__" rmdir /s /q __pycache__
if exist "Hazirlanan_PDFler\__pycache__" rmdir /s /q "Hazirlanan_PDFler\__pycache__"

echo.
echo [3/3] Derin Temizlik Opsiyonu (Veritabani ve Ayarlar)
set /p deep="Sahsi hafiza veritabanini (hodex_memory.db) ve ayarlari DA SILMEK ister misiniz? (E/H): "
if /i "%deep%"=="e" (
    if exist "hodex_memory.db" del /f /q hodex_memory.db
    if exist "config.json" del /f /q config.json
    echo Hafiza ve yapilandirma kayitlari tamamen silindi.
) else (
    echo Kisisel hatiralar ve ayarlar saklandi.
)

echo.
echo ==================================================================
echo            HODEX AI SISTEMDEN BASARIYLA KALDIRILDI!
echo ==================================================================
pause
