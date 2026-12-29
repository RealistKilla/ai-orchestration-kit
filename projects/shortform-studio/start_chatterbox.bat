@echo off
setlocal
cd /d "%~dp0tools\chatterbox"

echo ============================================================
echo  Shortform Studio - Local Chatterbox TTS (Resemble AI)
echo  RTX 5070 12GB (PyTorch CUDA 12.8 Blackwell)
echo ============================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo ERROR: Chatterbox venv not found at %~dp0tools\chatterbox\venv\Scripts\python.exe
    pause
    exit /b 1
)

venv\Scripts\python.exe gradio_tts_app.py %*
