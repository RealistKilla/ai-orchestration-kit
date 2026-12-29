@echo off
setlocal
cd /d "%~dp0ComfyUI"

echo ============================================================
echo  Shortform Studio - Local ComfyUI (RTX 5070 12GB Blackwell)
echo  URL: http://127.0.0.1:8188
echo  Tip: pass --lowvram for tight 14B VACE batches
echo ============================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo ERROR: ComfyUI virtual environment not found at %~dp0ComfyUI\venv\Scripts\python.exe
    pause
    exit /b 1
)

venv\Scripts\python.exe main.py --preview-method auto %*
