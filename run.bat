python -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt
streamlit run app.py
