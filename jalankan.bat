@echo off
setlocal
REM ============================================================
REM  ULTRA LAUNDRY - Sistem Administrasi Transaksi
REM  Menjalankan aplikasi Streamlit (Windows)
REM ============================================================
cd /d "%~dp0"

echo.
echo   ==============================================
echo     ULTRA LAUNDRY - Sistem Administrasi Transaksi
echo   ==============================================
echo.

set "PY="
set "SUMBER="

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
    set "SUMBER=.venv"
) else if exist ".laundryvenv\Scripts\python.exe" (
    set "PY=.laundryvenv\Scripts\python.exe"
    set "SUMBER=.laundryvenv"
)

if defined PY (
    echo [1/3] Memakai virtual environment "%SUMBER%".
) else (
    echo [1/3] Virtual environment tidak ditemukan, memakai Python sistem.
    where python >nul 2>nul
    if errorlevel 1 (
        echo.
        echo [GAGAL] Python tidak ditemukan di PATH.
        echo Pasang Python 3.11 atau lebih baru dari https://www.python.org/downloads/
        echo lalu jalankan ulang berkas ini.
        echo.
        pause
        exit /b 1
    )
    set "PY=python"
)

echo [2/3] Memeriksa Streamlit...
"%PY%" -c "import streamlit" >nul 2>nul
if errorlevel 1 (
    echo.
    echo Streamlit belum terpasang pada interpreter ini.
    echo Memasang dependensi dari requirements.txt...
    "%PY%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo [GAGAL] Pemasangan dependensi gagal. Periksa koneksi internet lalu coba lagi.
        echo.
        pause
        exit /b 1
    )
)

echo [3/3] Menjalankan Streamlit...
echo.
echo     Aplikasi akan terbuka di http://localhost:8501
echo     Tekan Ctrl+C di jendela ini untuk menghentikan.
echo.
"%PY%" -m streamlit run app.py
