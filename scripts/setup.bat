@echo off
echo ============================================================
echo   Causal Matrix LLM — Windows Setup
echo ============================================================

echo.
echo [1/4] Installing Python dependencies...
pip install -r requirements.txt

echo.
echo [2/4] Checking Ollama...
where ollama >nul 2>&1
if %errorlevel% neq 0 (
    echo   Ollama not found. Please install from: https://ollama.com
    echo   Then run this script again.
    pause
    exit /b 1
) else (
    echo   Ollama found.
)

echo.
echo [3/4] Pulling Mistral model (~4 GB, one-time download)...
ollama pull mistral

echo.
echo [4/4] Running test on sample data...
python run.py --tags data/samples/CGC_Causal.xlsx --historian data/samples/CGC_Historian.xlsx --plant-id CGC_01 --plant-name "CGC Compressor Unit" --skip-llm --output ./output/test

echo.
echo ============================================================
echo   Setup complete!
echo   Run: python run.py --help
echo ============================================================
pause
