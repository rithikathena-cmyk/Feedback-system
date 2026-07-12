# 🎓 Academic Feedback System

A full-stack, production-ready Student Feedback Management System built with **FastAPI** (Backend) and **Streamlit** (Frontend). This platform allows administrators to manage teaching staff, empowers teachers to create dynamic feedback questionnaires, and provides students with an intuitive portal to submit their course evaluations.

## 🚀 Key Features

*   **🔒 Secure Authentication:** 
    *   Stateless, role-based JWT (JSON Web Token) authentication.
    *   Secure sessions for Admins and Teachers.
    *   Implementation of both short-lived Access Tokens and long-lived Refresh Tokens.
    *   Password hashing using `bcrypt`.
*   **🛠️ Full CRUD Operations:** 
    *   Complete Create, Read, Update, and Delete endpoints for Admin management, Teachers, Questions, and Feedback.
*   **🧠 Advanced Business Logic:** 
    *   Dynamic scaling question counts (teachers can create 15 to 25 custom questions).
    *   Automated feedback processing and aggregated analytics reporting.
*   **📊 Interactive Analytics Dashboard:** 
    *   Beautiful data visualizations using **Plotly**.
    *   Includes Gauge charts for average ratings, Donut charts for positive/negative sentiment, and interactive Spline Line & Bar charts for question-by-question performance tracking.
*   **👨‍🎓 Dedicated Portals:** 
    *   **Admin Portal:** Manage staff and view system-wide reports.
    *   **Teacher Portal:** Generate questions and view class feedback analytics.
    *   **Student Portal:** Clean, distraction-free interface for submitting evaluations.

## 💻 Tech Stack

*   **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Passlib, python-jose (JWT)
*   **Frontend:** Python, Streamlit, Plotly, Pandas
*   **Database:** PostgreSQL / SQLite (Configurable via SQLAlchemy)

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/feedback-system.git
cd feedback-system
```

### 2. Set up the Backend (FastAPI)
```bash
cd backend

# Create a virtual environment
python -m venv venv
# Activate the virtual environment
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Run the FastAPI server (starts on http://localhost:8000)
uvicorn main:app --reload
```

### 3. Set up the Frontend (Streamlit)
Open a **new terminal window**, and ensure your virtual environment is activated.
```bash
cd streamlit

# Install frontend requirements (if separate)
pip install -r requirements.txt

# Run the Streamlit app (starts on http://localhost:8501)
streamlit run app.py
```

---

## 🧪 Testing the Flow (For Leads/QA)

Please refer to the [TESTING_FLOW.md](./TESTING_FLOW.md) document in the root of this repository for a comprehensive, step-by-step guide on how to test the end-to-end flow of the application from an Admin, Teacher, and Student perspective.

---

## 📁 Project Structure
```
feedback-system/
├── backend/
│   ├── main.py           # FastAPI application & endpoints
│   ├── models.py         # SQLAlchemy database models (if separated)
│   ├── requirements.txt  # Backend dependencies
│   └── .env              # Environment variables (Database URL, Secret Keys)
├── streamlit/
│   ├── app.py            # Streamlit entry point (Sidebar navigation)
│   ├── admin.py          # Admin Dashboard UI
│   ├── teacher.py        # Teacher Dashboard UI
│   ├── student.py        # Student Feedback UI
│   └── api.py            # Wrapper for FastAPI HTTP requests
├── TESTING_FLOW.md       # Step-by-step guide for testing
└── README.md             # Project documentation
```
