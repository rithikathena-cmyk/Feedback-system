# 🕵️‍♀️ End-to-End Testing Flow (For QA & Team Leads)

Hey there! If you're here to test the Feedback System and make sure everything is running smoothly, you're in the right place.

### 🚀 What's already built?
Before we dive into testing, here's a quick rundown of the heavy lifting that's already been done:
- **Full CRUD Operations**: The backend fully supports Creating, Reading, Updating, and Deleting for Admins, Teachers, Questions, and Feedback.
- **Smart Business Logic**: The system handles dynamic question limits (15-25 questions), processes all feedback, and crunches the numbers for some really cool analytics.
- **Bulletproof Security**: Everything is locked down behind stateless, role-based JWT authentication (using both short-lived Access Tokens and long-lived Refresh Tokens).

Ready to test it? Let's go! 👇

---

## 1. Getting the Engines Running

First things first, let's get the servers running.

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

## 2. The Admin Flow (Setting the Stage)

Let's make sure our Admins can manage their teaching staff!

1. Open up the app in your browser (usually `http://localhost:8501`).
2. Click on **Admin Portal** in the sidebar.
3. **Log in:**
   - **Username:** `admin`
   - **Password:** `admin123`
4. Let's create a test teacher:
   - Head over to the **Create Teacher** tab.
   - Throw in some dummy details (e.g., ID: `T100`, Name: `Demo Teacher`, Password: `password123`).
   - Hit **Create Teacher**.
5. Check the **Dashboard** tab to make sure your new teacher shows up in the list.

---

## 3. The Teacher Flow (Building the Survey)

Now, let's pretend to be the teacher we just created.

1. Use the sidebar to hop over to the **Teacher Portal**.
2. **Log in** with the credentials you just made:
   - **Teacher ID:** `T100` 
   - **Password:** `password123`
3. Time to create some questions:
   - Go to the **➕ Create Questions** tab.
   - Pick how many questions you want (between 15 and 25).
   - Type in some test questions (the 5 answer options will default from *Excellent* to *Needs Improvement*).
   - Click submit to lock them into the database!

---

## 4. The Student Flow (Leaving Feedback)

Let's switch gears and act like a student taking the survey.

1. Navigate to the **Student Portal** via the sidebar.
2. Enter a fake **Registration Number** (e.g., `REG999`).
3. You should immediately see the custom questions the teacher just created!
4. Go ahead and select random options for each question. Feel free to leave a remark at the bottom.
5. Click **Submit Feedback**.

---

## 5. The Payoff: Analytics! 📈

This is the fun part. Let's see all that data turn into beautiful charts.

1. Head back to either the **Teacher Portal** or the **Admin Portal**.
2. **If you're in the Teacher Portal:**
   - Click the **📊 Analytics** tab.
   - Check out the summary metrics (Total Students, Responses, Average Rating).
   - Admire the **Positive vs Negative Donut Chart** and the Detailed Pie Chart.
   - Scroll down to see the **Performance Trends** (the side-by-side Spline Line and Bar charts).
3. **If you're in the Admin Portal:**
   - Go to the **Dashboard** tab.
   - Select your demo teacher from the dropdown menu and click **View Report**.
   - You should see the exact same gorgeous charts that the teacher sees!

---

### 💡 Quick Troubleshooting Tips
- Seeing a `[WinError 10054] Connection forcibly closed` warning in your backend console? Don't panic! It just means Streamlit refreshed its connection to the backend. It's totally harmless.
- If you ever get locked out of the Admin portal, just head to the **Register** tab to create a brand new master admin account manually.
