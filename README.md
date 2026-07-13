# 🎓 Academic Feedback System
Hey there! 👋 Welcome to the Academic Feedback System.

We built this project to make collecting, managing, and analyzing student feedback as painless (and visually appealing!) as possible. Whether you're an admin managing dozens of teachers, a teacher trying to figure out how your latest lectures landed, or a student just wanting to leave an honest review, this system has a dedicated, easy-to-use portal just for you.

✨ What makes it special?
* **Rock-Solid Security**: We don't take any chances with user data. The app uses industry-standard JWT (JSON Web Tokens) with short-lived access tokens and refresh tokens, plus bcrypt for hashing passwords.
* **Fully Featured (CRUD)**: Admins can seamlessly create, read, update, and delete teacher accounts. Everything is wired up to a proper database backend.
* **Smart & Flexible**: Teachers aren't locked into rigid templates. They can dynamically generate anywhere from 15 to 25 custom questions for their students.
* **Beautiful Analytics**: We ditched the boring spreadsheets! Instead, we use Plotly to serve up gorgeous, interactive dashboards. You'll find gauge charts, positive/negative donut charts, and smooth trend lines that make spotting performance patterns a breeze.

💻 Under the Hood
Here is the tech stack powering the system:

* **Backend**: Python, FastAPI, SQLAlchemy
* **Frontend**: Python, Streamlit, Plotly
* **Database**: PostgreSQL / SQLite

🚀 How to Run It Locally
Want to take it for a spin? It's super easy to get running on your own machine.

### 1. Grab the code
```bash
git clone https://github.com/yourusername/feedback-system.git
cd feedback-system
```

### 2. Fire up the Backend
Open up a terminal and navigate to the backend folder:

```bash
cd backend

# It's always best to use a virtual environment!
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install the necessary packages
pip install -r requirements.txt

# Start the engine! (Note the new modular app structure)
uvicorn app.main:app --reload
```
*(Your backend is now happily running on http://localhost:8000)*

### 3. Launch the Frontend
Leave the backend running, open a new terminal window, and activate your virtual environment again.

```bash
cd streamlit

# Install frontend packages 
pip install -r requirements.txt

# Launch the app
streamlit run app.py
```
*(Boom! Your browser should automatically open to http://localhost:8501)*

🧪 Testing it out
If you're a QA tester or a team lead looking to verify that everything works end-to-end, we've got you covered.

Check out the `TESTING_FLOW.md` guide in this folder. It walks you through the exact steps to log in as an Admin, create a teacher, set up questions, submit a mock student review, and watch the analytics dashboard light up!

📁 Project Structure
Curious about how the files are organized? Here's a quick map:

```text
feedback-system/
├── backend/
│   ├── app/
│   │   ├── main.py            # The brains (FastAPI initialization)
│   │   ├── config.py          # Configuration and settings
│   │   ├── database.py        # Database setup and sessions
│   │   ├── openapi.py         # Custom OpenAPI schema
│   │   ├── models/            # Database structures (tables)
│   │   ├── schemas/           # Pydantic schemas for data validation
│   │   ├── routers/           # API Endpoints
│   │   ├── repositories/      # Database interaction layer
│   │   ├── services/          # Business logic and complex operations
│   │   └── security/          # JWT authentication and password hashing
│   └── .env                   # Keep your secrets (like DB URLs) safe here!
├── streamlit/
│   ├── app.py                 # The main entry point for the frontend
│   ├── admin.py               # Admin Dashboard
│   ├── teacher.py             # Teacher Dashboard
│   ├── student.py             # Student Feedback Portal
│   └── api.py                 # Helper file to talk to the backend
├── TESTING_FLOW.md            # A handy guide for testing the flow
└── README.md                  # You are here!
```
