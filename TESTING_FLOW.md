# End-to-End Testing Flow (For Leads / QA)

### 🚀 Features Overview (Completed)
Before testing the flow, please note that the following core systems have been fully implemented and integrated:
- **Full CRUD Operations**: Create, Read, Update, and Delete endpoints for Admin, Teachers, Questions, and Feedback.
- **Business Logic**: Advanced analytics, feedback processing, scaling dynamic question counts, and aggregated reporting.
- **Secure Authentication**: Stateless, role-based JWT (JSON Web Token) authentication ensuring secure sessions for both Admins and Teachers (includes both short-lived Access Tokens and long-lived Refresh Tokens).

---

This document outlines the step-by-step process for a Team Lead to verify the complete functionality of the Feedback System, starting from the Admin portal down to Student submissions and Analytics.

---

## 1. Environment Setup

Make sure both the backend and frontend are running.

**Start the Backend (FastAPI):**
```bash
cd backend
uvicorn main:app --reload
```

**Start the Frontend (Streamlit):**
```bash
cd streamlit
streamlit run app.py
```

---

## 2. Admin Flow (Management)

1. Open the **Streamlit Frontend** in your browser (usually `http://localhost:8501`).
2. Select **Admin Portal** from the sidebar.
3. **Login credentials:**
   - **Username:** `admin`
   - **Password:** `admin123`
4. **Create a Teacher:**
   - Go to the **Create Teacher** tab.
   - Fill in the details (e.g., ID: `T100`, Name: `Demo Teacher`, Password: `password123`).
   - Click **Create Teacher**.
5. Verify the teacher appears in the **Dashboard** tab under the Teacher List.

---

## 3. Teacher Flow (Question Creation)

1. Use the Streamlit sidebar to navigate to the **Teacher Portal**.
2. **Login credentials:**
   - **Teacher ID:** `T100` (or whatever ID you just created)
   - **Password:** `password123`
3. **Create Questions:**
   - Go to the **➕ Create Questions** tab.
   - Choose the number of questions to create (between 15 and 25).
   - Fill in the questions (the 5 options will default to Excellent -> Needs Improvement).
   - Submit to save them to the database.

---

## 4. Student Flow (Submitting Feedback)

1. Navigate to the **Student Portal** using the sidebar.
2. Enter a mock **Registration Number** (e.g., `REG999`).
3. The system will display the questions created by the teacher.
4. Select random options for each question and optionally leave a remark at the end.
5. Click **Submit Feedback**.

---

## 5. Analytics Verification (The Payoff)

1. Navigate back to either the **Teacher Portal** or the **Admin Portal**.
2. **Teacher Portal Check:**
   - Go to the **📊 Analytics** tab.
   - Verify the summary metrics have updated (Total Students, Responses, Average Rating).
   - Check the **Good vs Bad Donut Chart** and the **Pie Chart**.
   - Review the **Performance Trends Across Questions** (Line and Bar charts side-by-side).
3. **Admin Portal Check:**
   - Go to the **Dashboard** tab.
   - Select your demo teacher from the **Select Teacher for Report** dropdown.
   - Click **View Report**.
   - Verify the Admin has access to the exact same detailed visual charts as the teacher.

---

### Troubleshooting
- If you encounter a `[WinError 10054] Connection forcibly closed` in the backend console during this test, it is harmless. It simply means Streamlit refreshed its connection to the backend.
- If you get an `Invalid Login` for the Admin, try navigating to the **Register** tab in the Admin portal to create a new master admin account manually.
