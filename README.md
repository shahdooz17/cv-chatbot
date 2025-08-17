🚀 Streamlit + FastAPI Project
==============================

This project has **two parts** working together:

1.  **Frontend (Streamlit UI)** → runs on **<http://localhost:8501>**

2.  **Backend (FastAPI API)** → runs on **<http://localhost:8000>**

The Streamlit app is just the user interface. It communicates with the FastAPI backend to process requests and display results.

* * * * *

📌 Overview
-----------

-   **FastAPI** handles the backend logic and provides API endpoints.

-   **Streamlit** provides an interactive, modern frontend for users.

-   The two apps run **independently** but communicate over HTTP.

* * * * *

⚙️ Installation & Setup
-----------------------

### 1\. Clone the repo

`git clone https://github.com/your-username/your-repo.git`

`cd your-repo`

### 2\. Create and activate a virtual environment

`python -m venv venv`

`source venv/bin/activate   # Mac/Linux`

`venv\Scripts\activate      # Windows`

### 3\. Install dependencies

`pip install -r requirements.txt`

* * * * *

▶️ Running the Apps
-------------------

### Start FastAPI Backend

In **one terminal**, run:

`uvicorn main:app --reload --host 0.0.0.0 --port 8000`

-   `main` → Python file where your FastAPI app is (`main.py`)

-   `app` → the FastAPI instance

👉 Backend available at: **<http://localhost:8000>**

* * * * *

### Start Streamlit Frontend

In **another terminal**, run:

`streamlit run app.py`

👉 Frontend available at: **<http://localhost:8501>**

* * * * *

✅ How It Works
--------------

-   Streamlit frontend calls FastAPI backend (`http://localhost:8000`)

-   Backend processes the request and sends a response

-   Streamlit displays the results to the user
