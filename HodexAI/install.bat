@echo off
title HODEX AI - Kurulum Merkezi
color 0B

echo =========================================================
echo               HODEX AI - KURULUM SISTEMI
echo =========================================================
echo.

:: KOMUT PARZLEME HATALARINA KARSI FLAT (GOTO) YAPI
python --version >nul 2>&1
if %errorlevel% EQU 0 goto var_python

py --version >nul 2>&1
if %errorlevel% EQU 0 goto var_py

python3 --version >nul 2>&1
if %errorlevel% EQU 0 goto var_python3

goto hata_yok

:var_python
set PY_CMD=python
goto basla

:var_py
set PY_CMD=py
goto basla

:var_python3
set PY_CMD=python3
goto basla

:hata_yok
echo [HATA] Sistem Python komutunu tanimiyor!
echo Lutfen kurulumda "Add Python to PATH" isaretlendiginden emin olun.
pause
exit /b

:basla
echo Python 3.12+ Algilandi: %PY_CMD%
echo.
echo [1/3] Sanal Ortam (venv) Olusturuluyor...
%PY_CMD% -m venv venv

if not exist "venv\Scripts\activate" (
    echo [HATA] Sanal ortam venv klasoru olusturulamadi!
    pause
    exit /b
)

echo.
echo [2/3] Kutuphaneler Kuruluyor (Internet hiziniza gore 1-2 dk surebilir)...
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo [3/3] Hafiza ve Takvim Veritabani Hazirlaniyor...
python memory.py

echo.
echo =========================================================
echo         KURULUM BASARIYLA TAMAMLANDI!
echo =========================================================
echo Artik bu pencereyi kapatip 'start.bat' ile HODEX'i baslatabilirsiniz.
pause
