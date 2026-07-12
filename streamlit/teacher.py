import streamlit as st
from api import api
import pandas as pd

# ====================== SESSION STATE ======================
if "teacher_logged_in" not in st.session_state:
    st.session_state.teacher_logged_in = False
    st.session_state.teacher_token = None
    st.session_state.teacher_id = None


# ====================== HELPER ======================
def show_api_error(response):
    st.error(f"Status: {response.status_code}")
    try:
        st.json(response.json())
    except Exception:
        st.write(response.text)


# ====================== TEACHER LOGIN ======================
def teacher_login():
    st.subheader("Teacher Login")

    teacher_id = st.text_input("Teacher ID")
    password = st.text_input("Password", type="password")

    if st.button("Login", key="teacher_login_button", width="stretch"):
        if not teacher_id or not password:
            st.warning("Please enter Teacher ID and Password.")
            return

        try:
            response = api.post(
                "/auth/teacher/login", 
                form_data={
                    "username": teacher_id,
                    "password": password
                }
            )

            if response.status_code == 200:
                data = response.json()
                st.session_state.teacher_logged_in = True
                st.session_state.teacher_token = data.get("access_token")
                st.session_state.teacher_id = teacher_id

                st.toast("Login Successful", icon="✅")
                st.rerun()
            else:
                st.toast("Invalid Login", icon="❌")

        except Exception as e:
            st.error(str(e))


# ====================== EDIT DIALOG ======================
@st.dialog("✏ Update Question")
def edit_dialog(q):
    question = st.text_input("Question", value=q["question"])

    options = []
    for i, opt in enumerate(q["options"]):
        options.append(
            st.text_input(
                f"Option {i+1}",
                value=opt["option_text"],
                key=f"dialog_opt_{i}",  # unique keys for each option
            )
        )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save", type="primary", width="stretch"):
            payload = {
                "teacher_id": st.session_state.get("teacher_id"),
                "question": question,
                "options": [{"option_text": x} for x in options],
            }
            resp = api.put(
                f"/feedback/questions/{q['id']}",
                payload,
                st.session_state.get("teacher_token"),
            )
            if resp.status_code == 200:
                st.toast("Question updated successfully!", icon="✅")
                del st.session_state.edit_question
                st.rerun()
            else:
                show_api_error(resp)

    with col2:
        if st.button("Cancel", width="stretch"):
            del st.session_state.edit_question
            st.rerun()


# ====================== ANALYTICS DASHBOARD ======================
def analytics_dashboard():
    st.header("📊 Analytics")

    try:
        with st.spinner("Crunching data for Analytics Dashboard..."):
            response = api.get(
                f"/feedback/teachers/{st.session_state.get('teacher_id')}/analytics",
                st.session_state.get("teacher_token"),
            )

        if response.status_code != 200:
            show_api_error(response)
            return

        data = response.json()

        # Summary
        st.subheader("📌 Summary")
        summary = data["summary"]
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Questions", summary["total_questions"])
        with col2:
            st.metric("Students", summary["students"])
        with col3:
            st.metric("Responses", summary["responses"])
        with col4:
            st.metric("Average Rating", f"{summary['average_rating']:.2f} ⭐")

        st.divider()

        # Overall distribution
        st.subheader("🍩 Overall Rating Distribution")
        dist = data["distribution"]
        ratings = ["Excellent", "Very Good", "Good", "Average", "Needs Improvement"]
        
        col_dist1, col_chart1, col_chart2 = st.columns([1, 2, 2])
        
        with col_dist1:
            for rating in ratings:
                st.metric(rating, dist.get(rating, 0))
        
        # Standard Pie Chart
        with col_chart1:
            dist_data = {r: dist.get(r, 0) for r in ratings if dist.get(r, 0) > 0}
            if dist_data:
                chart_df = pd.DataFrame({
                    "Rating": list(dist_data.keys()),
                    "Count": list(dist_data.values())
                })
                import plotly.express as px
                fig = px.pie(chart_df, values='Count', names='Rating', hole=0.4,
                             title="Detailed Breakdown",
                             color='Rating',
                             color_discrete_map={
                                 "Excellent": "#00CC96",
                                 "Very Good": "#636EFA",
                                 "Good": "#AB63FA",
                                 "Average": "#FFA15A",
                                 "Needs Improvement": "#EF553B"
                             })
                fig.update_traces(textposition='inside', textinfo='percent+label', pull=[0.05]*len(dist_data))
                fig.update_layout(margin=dict(t=30, b=0, l=0, r=0), showlegend=False)
                import uuid
                st.plotly_chart(fig, width='stretch', key=str(uuid.uuid4()))

        # Good vs Bad Donut Chart
        with col_chart2:
            good = dist.get("Excellent", 0) + dist.get("Very Good", 0) + dist.get("Good", 0)
            bad = dist.get("Average", 0) + dist.get("Needs Improvement", 0)
            if good > 0 or bad > 0:
                gb_df = pd.DataFrame({"Category": ["Positive 🟢", "Negative 🔴"], "Count": [good, bad]})
                fig_gb = px.pie(gb_df, values='Count', names='Category', hole=0.6,
                                title="Positive vs Negative",
                                color='Category',
                                color_discrete_map={"Positive 🟢": "#00CC96", "Negative 🔴": "#EF553B"})
                fig_gb.update_traces(textposition='inside', textinfo='percent')
                fig_gb.update_layout(margin=dict(t=30, b=0, l=0, r=0), showlegend=True, 
                                     legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5))
                st.plotly_chart(fig_gb, width='stretch', key=str(uuid.uuid4()))

        st.divider()

        # Performance Trends
        st.subheader("📈 Performance Trends Across Questions")
        
        trend_data = []
        for index, item in enumerate(data["question_analysis"], start=1):
            total = sum(item.get(r, 0) for r in ratings)
            if total > 0:
                score = (5*item.get("Excellent", 0) + 4*item.get("Very Good", 0) + 
                         3*item.get("Good", 0) + 2*item.get("Average", 0) + 
                         1*item.get("Needs Improvement", 0)) / total
            else:
                score = 0
            trend_data.append({"Question": f"Q{index}", "Average Score": score})

        if trend_data:
            trend_df = pd.DataFrame(trend_data)
            
            c1, c2 = st.columns(2)
            
            with c1:
                fig_line = px.line(trend_df, x="Question", y="Average Score", markers=True,
                                   title="Trend Line (Score Progression)")
                fig_line.update_traces(line_color="#636EFA", marker=dict(size=8, color="#00CC96"), line_shape="spline", fill='tozeroy', fillcolor="rgba(99, 110, 250, 0.2)")
                fig_line.update_layout(yaxis_range=[0, 5], margin=dict(t=30, b=0, l=0, r=0))
                st.plotly_chart(fig_line, width='stretch', key=str(uuid.uuid4()))

            with c2:
                fig_bar = px.bar(trend_df, x="Question", y="Average Score", text_auto='.2f',
                                 title="Score per Question (Bar Comparison)",
                                 color="Average Score", color_continuous_scale="Tealgrn")
                fig_bar.update_layout(yaxis_range=[0, 5], margin=dict(t=30, b=0, l=0, r=0), coloraxis_showscale=False)
                fig_bar.update_traces(marker_line_color='black', marker_line_width=1, opacity=0.8)
                st.plotly_chart(fig_bar, width='stretch', key=str(uuid.uuid4()))
                
        st.divider()

        # Question-wise analysis
        st.subheader("📋 Question-wise Analysis")
        search = st.text_input(
            "🔍 Search Question", placeholder="Search by question..."
        )

        found = False
        for index, item in enumerate(data["question_analysis"], start=1):
            if search and search.lower() not in item["question"].lower():
                continue

            found = True
            total = sum(
                item[r]
                for r in [
                    "Excellent",
                    "Very Good",
                    "Good",
                    "Average",
                    "Needs Improvement",
                ]
            )

            with st.expander(
                f"Q{index}. {item['question']} ({total} Responses)", expanded=False
            ):
                col1, col2, col3, col4, col5 = st.columns(5)
                col1.metric("⭐ Excellent", item["Excellent"])
                col2.metric("🌟 Very Good", item["Very Good"])
                col3.metric("👍 Good", item["Good"])
                col4.metric("🙂 Average", item["Average"])
                col5.metric("⚠ Needs Improvement", item["Needs Improvement"])

                import plotly.express as px
                chart = pd.DataFrame(
                    {
                        "Rating": ratings,
                        "Responses": [
                            item["Excellent"],
                            item["Very Good"],
                            item["Good"],
                            item["Average"],
                            item["Needs Improvement"],
                        ]
                    }
                )
                
                fig_bar = px.bar(chart, x="Rating", y="Responses", color="Rating", text_auto=True,
                                 color_discrete_map={
                                     "Excellent": "#00CC96",
                                     "Very Good": "#636EFA",
                                     "Good": "#AB63FA",
                                     "Average": "#FFA15A",
                                     "Needs Improvement": "#EF553B"
                                 })
                import uuid
                fig_bar.update_layout(showlegend=False, xaxis_title="", yaxis_title="Responses")
                st.plotly_chart(fig_bar, width='stretch', key=str(uuid.uuid4()))

        if not found:
            st.info("No questions found matching your search.")

        st.divider()

        # Performance summary
        st.subheader("🏆 Performance Summary")
        performance = data["performance"]
        best = performance["best_question"]
        lowest = performance["lowest_question"]

        col1, col2 = st.columns(2)
        with col1:
            st.success("🏆 Best Rated Question")
            st.write(f"**{best.get('question', 'N/A')}**")
            st.metric("Rating", f"{best.get('score', 0):.2f} ⭐")
        with col2:
            st.warning("⚠ Lowest Rated Question")
            st.write(f"**{lowest.get('question', 'N/A')}**")
            st.metric("Rating", f"{lowest.get('score', 0):.2f} ⭐")

        st.divider()

        # Student remarks
        st.subheader("💬 Student Remarks")
        remarks = data.get("remarks", [])
        if remarks:
            html_content = '<div class="remarks-container">'
            for remark in remarks[:30]:
                if remark and str(remark).strip():
                    html_content += f'<div class="remark-card">{remark}</div>'
            html_content += '</div>'
            st.markdown(html_content, unsafe_allow_html=True)
        else:
            st.info("No remarks provided yet.")

    except Exception as e:
        st.error(f"Failed to load analytics: {str(e)}")


# ====================== VIEW / MANAGE QUESTIONS ======================
def view_questions():
    st.header("📝 Manage Questions")

    try:
        response = api.get(
            f"/feedback/teachers/{st.session_state.get('teacher_id')}/questions",
            st.session_state.get("teacher_token"),
        )

        if response.status_code != 200:
            show_api_error(response)
            return

        questions = response.json()

        if not questions:
            st.info("No questions created yet.")
            return

        # Search filter
        search = st.text_input(
            "🔍 Search Question", placeholder="Filter by question text..."
        )
        filtered = [
            q
            for q in questions
            if not search or search.lower() in q["question"].lower()
        ]

        if not filtered:
            st.info("No matching questions.")
            return

        # Display each question with Update/Delete buttons
        for q in filtered:
            col1, col2, col3 = st.columns([8, 1, 1])

            with col1:
                st.markdown(f"**Q{q['id']}. {q['question']}**")
                for opt in q["options"]:
                    st.caption(f"{opt['option_order']}. {opt['option_text']}")

            with col2:
                if st.button("✏ Update", key=f"edit_{q['id']}", width="stretch"):
                    st.session_state.edit_question = q
                    st.rerun()  # Rerun to open the dialog

            with col3:
                if st.button("🗑 Delete", key=f"delete_{q['id']}", width="stretch"):
                    resp = api.delete(
                        f"/feedback/questions/{q['id']}?teacher_id={st.session_state.get('teacher_id')}",
                        st.session_state.get("teacher_token"),
                    )
                    if resp.status_code in [200, 204]:
                        st.toast("Question deleted.", icon="🗑")
                        st.rerun()
                    else:
                        show_api_error(resp)

            st.divider()

        # Show the edit dialog if a question is selected
        if "edit_question" in st.session_state:
            edit_dialog(st.session_state.edit_question)

    except Exception as e:
        st.error(str(e))


# ====================== CREATE QUESTIONS ======================
def create_questions():
    st.header("➕ Create Questions")

    num_questions = st.number_input("Number of questions to create (15-25)", min_value=15, max_value=25, value=15, step=1)

    with st.form("create_question_form"):
        questions = []
        for i in range(num_questions):
            st.markdown(f"### Question {i+1}")
            question = st.text_input("Question", key=f"question_{i}")

            c1, c2 = st.columns(2)
            with c1:
                o1 = st.text_input("Option 1", value="Excellent", key=f"o1_{i}")
                o2 = st.text_input("Option 2", value="Very Good", key=f"o2_{i}")
                o3 = st.text_input("Option 3", value="Good", key=f"o3_{i}")
            with c2:
                o4 = st.text_input("Option 4", value="Average", key=f"o4_{i}")
                o5 = st.text_input("Option 5", value="Needs Improvement", key=f"o5_{i}")

            questions.append(
                {
                    "question": question,
                    "options": [
                        {"option_text": o1},
                        {"option_text": o2},
                        {"option_text": o3},
                        {"option_text": o4},
                        {"option_text": o5},
                    ],
                }
            )
            st.divider()

        submit = st.form_submit_button("✅ Create Questions", width="stretch")

    if submit:
        for q in questions:
            if not q["question"].strip():
                st.error("All questions must have text.")
                return

        payload = {
            "teacher_id": st.session_state.get("teacher_id"),
            "questions": questions,
        }
        response = api.post(
            "/feedback/questions",
            payload,
            st.session_state.get("teacher_token"),
        )
        if response.status_code in [200, 201]:
            st.toast(f"{num_questions} questions created successfully!", icon="✅")
            st.rerun()
        else:
            show_api_error(response)


# ====================== REPORT DOWNLOAD PAGE ======================
def download_report():
    st.header("📄 Download Reports")
    
    teacher_id = st.session_state.get("teacher_id")
    token = st.session_state.get("teacher_token")

    if teacher_id:
        # Fetch analytics data to generate CSV
        analytics_resp = api.get(
            f"/feedback/teachers/{teacher_id}/analytics", token
        )
        if analytics_resp.status_code == 200:
            data = analytics_resp.json()
            q_analysis = data.get("question_analysis", [])
            if q_analysis:
                import pandas as pd

                df = pd.DataFrame(q_analysis)
                csv_data = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📊 Download Excel Report",
                    data=csv_data,
                    file_name=f"teacher_{teacher_id}_report.csv",
                    mime="text/csv",
                    width='stretch',
                )
            else:
                st.button(
                    "📊 Excel Report", disabled=True, width='stretch'
                )
                st.error("No data available to export.")
        else:
            st.button("📊 Excel Report", disabled=True, width='stretch')
            st.error("Unable to load data for export.")
    else:
        st.button("📊 Excel Report", disabled=True, width='stretch')


# ====================== UPLOAD PDF ======================
def upload_pdf_page():
    st.header("📄 Upload PDF (Topic Extraction)")
    st.info("Coming soon!")


# ====================== TEACHER DASHBOARD ======================
def teacher_dashboard():
    # ---- Session validation (fixes black screen on refresh) ----
    if not st.session_state.get("teacher_logged_in", False):
        st.warning("Please login.")
        st.rerun()

    if not st.session_state.get("teacher_id"):
        st.warning("Session expired.")
        st.session_state.teacher_logged_in = False
        st.rerun()

    # Fetch teacher info for header
    try:
        resp = api.get(
            f"/feedback/teachers/{st.session_state.get('teacher_id')}/analytics",
            st.session_state.get("teacher_token"),
        )
        if resp.status_code == 200:
            teacher_info = resp.json()["teacher"]
        else:
            st.error("Unable to load teacher info")
            return
    except Exception:
        st.error("Connection error")
        return

    st.title(f"👨‍🏫 Welcome, {teacher_info['name']}")
    st.caption(
        f"ID: {teacher_info['teacher_id']}  |  Department: {teacher_info['department']}"
    )

    st.divider()

    # Navigation menu using tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Analytics", 
        "📝 Questions", 
        "➕ Create Questions", 
        "📄 Download Report", 
        "📄 Upload PDF"
    ])

    with tab1:
        analytics_dashboard()
    
    with tab2:
        view_questions()
        
    with tab3:
        create_questions()
        
    with tab4:
        download_report()
        
    with tab5:
        upload_pdf_page()

    st.write("")

    # Logout button (always visible at bottom)
    if st.button("🚪 Logout", width="stretch"):
        st.session_state.teacher_logged_in = False
        st.session_state.teacher_token = None
        st.session_state.teacher_id = None
        st.rerun()


# ====================== MAIN ======================
def teacher_portal():
    # Stronger session check before entering dashboard
    if st.session_state.get("teacher_logged_in", False) and st.session_state.get(
        "teacher_id"
    ):
        teacher_dashboard()
    else:
        teacher_login()
