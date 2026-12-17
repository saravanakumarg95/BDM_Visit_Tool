#!/bin/sh
set -e
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
streamlit run app.py

