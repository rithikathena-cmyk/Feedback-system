import streamlit as st
from api import api


# ====================== SESSION STATE ======================
# (These initialisers are still useful, but .get() protects
#  even if they were missed.)
if "student_logged_in" not in st.session_state:
    st.session_state.student_logged_in = False
    st.session_state.student_token = None
    st.session_state.register_no = None
    st.session_state.feedback_submitted = False


# ====================== HELPER FUNCTIONS ======================
def show_api_error(response):
    try:
        st.error(response.json().get("detail", "Request failed"))
    except Exception:
        st.error(response.text or "Unknown error occurred")


def student_login():
    st.subheader("Student Login")
    
    register_no = st.text_input("Register Number")

    if st.button("Login", key="student_login_button", width="stretch"):
        if not register_no:
            st.warning("Please enter Register Number.")
            return

        try:
            with st.spinner("Logging in..."):
                response = api.post(
                    f"/feedback/student/login?register_no={register_no}",
                    {}
                )

            if response.status_code == 200:
                data = response.json()
                st.session_state.student_logged_in = True
                st.session_state.student_token = data.get("access_token")
                st.session_state.register_no = register_no
                st.toast("Login Successful", icon="✅")
                st.rerun()
            else:
                st.toast("Invalid Login", icon="❌")
                try:
                    st.error(response.json().get("detail", "Login Failed"))
                except:
                    st.error("Login Failed")
        except Exception as e:
            st.error(str(e))


def submit_feedback():
    st.header("Student Feedback")
    
    try:
        with st.spinner("Loading feedback questions..."):
            response = api.get(
                "/feedback/student/questions",
                st.session_state.get("student_token")  # safe
            )
        
        if response.status_code != 200:
            show_api_error(response)
            return

        questions = response.json()
        
        if not questions:
            st.info("No Questions Available.")
            return

        with st.form("feedback_form"):
            responses = []
            
            for q in questions:
                st.subheader(q["question"])

                options = {
                    opt["option_text"]: opt["option_order"]
                    for opt in q["options"]
                }

                selected_text = st.radio(
                    "Select your answer",
                    options=list(options.keys()),
                    key=f"q_{q['id']}"
                )

                remark = st.text_input(
                    "Remark (Optional)",
                    key=f"remark_{q['id']}"
                )

                responses.append({
                    "question_id": q["id"],
                    "selected_text": selected_text,
                    "options": options,
                    "remark": remark
                })

                st.divider()

            submitted = st.form_submit_button(
                "Submit Feedback",
                width="stretch",
                type="primary"
            )

        if submitted:
            final_responses = []
            for resp in responses:
                final_responses.append({
                    "question_id": resp["question_id"],
                    "option_order": resp["options"][resp["selected_text"]],
                    "remark": st.session_state.get(f"remark_{resp['question_id']}", "")
                })

            payload = {
                "register_no": st.session_state.get("register_no"),
                "responses": final_responses
            }

            with st.spinner("Submitting feedback..."):
                response = api.post(
                    "/feedback/submit",
                    payload,
                    st.session_state.get("student_token")
                )

            if response.status_code in [200, 201]:
                st.session_state.feedback_submitted = True
                st.toast("Feedback Submitted Successfully!", icon="🎉")
                st.balloons()
                st.rerun()
            else:
                show_api_error(response)

    except Exception as e:
        st.error(str(e))


def student_dashboard():
    if st.session_state.get("feedback_submitted", False):
        st.info("Feedback has already been submitted for this session.")
    else:
        submit_feedback()

def student_portal():
    # ---------- IMPROVED CONDITION ----------
    if st.session_state.get("student_logged_in", False):
        student_dashboard()
    else:
        student_login()