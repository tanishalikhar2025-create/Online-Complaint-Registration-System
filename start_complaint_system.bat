@echo off
cd /d "C:\Users\tanisha-likhar\project1"

call venv\Scripts\activate

start "" http://localhost:8501

python -m streamlit run app.py

pause