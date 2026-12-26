# ThreatFusion AI 🛡️
### AI-Powered Cyber Threat Intelligence and Investigation Platform

ThreatFusion AI is an academic project developed for the **Advanced Database Management Systems Laboratory (ADBMSL)** and **Artificial Intelligence Laboratory (AIL)** at the Department of Computer Science, University of Engineering and Technology (UET), Lahore.

It combines machine learning, database management, and a web-based dashboard to support the classification and investigation of cybersecurity threat reports.

## 👩‍💻 Project Team

- Zainab Nasir
- Zainab Gul

## ✨ Key Features

- AI-based classification of threat reports.
- Classification into Phishing, Malware, and Ransomware categories.
- TF-IDF text feature extraction.
- Logistic Regression classification model.
- Threat report submission and management.
- CRUD operations through a FastAPI backend.
- MongoDB database integration.
- Threat correlation using shared indicators and text similarity.
- Interactive Streamlit dashboard.
- MongoDB replica-set implementation for database replication.

## 🧰 Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MongoDB |
| Database Driver | PyMongo |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Classification | Logistic Regression |
| Data Handling | Pandas |

## 🏗️ Project Structure

```text
ThreatFusionCode/
│
├── ai_engine/
│   ├── threat_dataset.csv
│   ├── threat_classifier.pkl
│   ├── predict.py
│   └── train_model.py
│
├── backend/
│   ├── main.py
│   └── services/
│       ├── db.py
│       └── threat_correlation.py
│
├── database/
│   └── scripts/
│
├── frontend/
│   └── app.py
│
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/ThreatFusion-AI.git
cd ThreatFusion-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file using the configuration expected by `backend/services/db.py`.

Do not upload credentials or private configuration files to GitHub.

### 5. Configure MongoDB

Ensure MongoDB is installed and running. For the original local replica-set configuration, the three MongoDB nodes use ports:

- 27017
- 27018
- 27019

Configure the replica set and connection URI according to your local MongoDB setup.

### 6. Start the FastAPI backend

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation:

`http://127.0.0.1:8000/docs`

### 7. Start the Streamlit frontend

Open another terminal:

```bash
python -m streamlit run frontend/app.py
```

Dashboard:

`http://localhost:8501`

## 🤖 AI Model

The prototype uses a TF-IDF vectorizer and Logistic Regression classifier.

The dataset contains 24 labelled examples across three categories:

- Phishing
- Malware
- Ransomware

Preliminary four-fold stratified cross-validation produced an accuracy of 75%.

**Note:** The dataset is small and the model is an academic prototype. Its performance should not be interpreted as production-grade threat detection.

## 🗄️ Database

The application uses MongoDB with collections including:

- `threats`
- `analysis`
- `alerts`
- `sources`

The implemented prototype demonstrates CRUD operations, indexing, aggregation, and replica-set replication.

The three replica-set members were configured locally on one machine; this is not equivalent to geographically distributed database deployment.

## ⚠️ Limitations

- Limited labelled training dataset.
- Classification results require further validation.
- Threat correlation indicates possible relationships, not confirmed attribution.
- Production deployment requires stronger database security and authentication.
- The local replica set does not provide protection against physical machine failure.

## 🎓 Academic Purpose

Developed as a combined academic project for ADBMSL and AIL at UET Lahore.

---

**ThreatFusion AI — Turning Threat Reports into Actionable Intelligence.**