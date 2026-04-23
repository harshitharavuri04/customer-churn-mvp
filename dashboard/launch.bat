@echo off
echo Starting Customer Churn Prediction Dashboard...
echo Installing requirements...

pip install -r requirements.txt

echo Launching Streamlit dashboard...
echo Dashboard will open in your browser at http://localhost:8501

streamlit run streamlit_app.py --server.port 8501 --server.address localhost
pause
