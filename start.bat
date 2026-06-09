@echo off
setlocal
chcp 65001 > nul

echo ========================================
echo    RAG QA System Launcher
echo ========================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo ERROR: Python virtual environment not found
    echo Please run install.bat first
    pause
    exit /b 1
)

echo [CHECK] Checking Ollama service...
curl -s http://localhost:11434 > nul 2>&1
if errorlevel 1 (
    echo WARNING: Ollama service not running
    echo Please ensure Ollama is installed and running
    echo Start command: ollama serve
    echo.
    set /p continue="Continue launching app? (Y/N): "
    if /i not "%continue%"=="Y" exit /b 0
)

echo.
echo [INFO] Starting RAG QA System...
echo [INFO] App will open in browser automatically
echo [INFO] Do not close this window
echo.
echo ========================================
echo.

call venv\Scripts\activate
streamlit run app.py --server.headless true --server.port 8501

echo.
echo [INFO] App stopped
pause
endlocal