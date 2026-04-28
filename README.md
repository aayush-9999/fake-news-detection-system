pip freeze > requirements.txt# Fake News Detection System

## 🚀 Overview

This project detects whether news is **Real or Fake** using:

* DistilBERT (Transformer model)
* FastAPI (Backend API)
* Streamlit (Frontend UI)

---

## 🧠 Features

* Text-based fake news detection
* News article URL detection
* REST API using FastAPI
* Interactive UI using Streamlit

---

## ⚙️ Setup

### 1. Clone repo

```
git clone <your-repo-link>
cd fake-news-detection-system
```

### 2. Install dependencies

```
pip install -r requirements.txt
```

---

## ▶️ Run Backend

```
uvicorn backend.main:app --reload
```

Open:
http://127.0.0.1:8000/docs

---

## ▶️ Run Frontend

```
python -m streamlit run app/11_streamlit_app.py
```

---

## ⚠️ Note

Model files are not included due to size.
Download model from:
(ADD YOUR DRIVE LINK HERE)

---

## 📊 Tech Stack

* Python
* FastAPI
* Streamlit
* Transformers (DistilBERT)
* BeautifulSoup
