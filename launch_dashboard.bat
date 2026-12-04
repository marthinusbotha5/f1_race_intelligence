@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m streamlit run app.py
) else (
    echo No local virtual environment found.
    echo Install dependencies first: python -m pip install -r requirements.txt
    python -m streamlit run app.py
)
pause
