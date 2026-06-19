@echo off
title HODEX AI - Core Yapay Zeka Sunucusu
color 0A

echo =========================================================
echo              HODEX AI - BASLATILMA PROTOKOLU
echo =========================================================
echo.

if exist "venv\Scripts\activate" goto calistir

echo [HATA] Sanal ortam (venv) bulunamadi!
echo Lutfen once 'install.bat' dosyasini calistirin.
echo Kurulum isleminde sorun yasiyorsaniz 'kurulum.py' dosyasina cift tiklayabilirsiniz.
pause
exit /b

:calistir
call venv\Scripts\activate

echo Tarayici Arayuzu Otomatik Olarak Baslatiliyor...
start http://127.0.0.1:5000

echo.
echo HODEX AI Sunucusu Calisiyor... Lutfen bu pencereyi ACIK TUTUN!
echo =========================================================
python app.py

pause
