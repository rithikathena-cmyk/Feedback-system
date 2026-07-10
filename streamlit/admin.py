import streamlit as st
import pandas as pd
from api import api
import plotly.express as px



def admin_login():
    st.title("🛡 Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Login", width="stretch"):
            response = api.post(
                "/admin/login",
                {},
                params={
                    "username": username,
                    "password": password
                }
            )

            if response.status_code == 200:
                st.session_state.admin_logged_in = True
                st.session_state.admin_id = response.json()["admin_id"]
                st.toast("Login Successful", icon="✅")
                st.rerun()
            else:
                st.toast("Invalid Login", icon="❌")

    with col2:
        if st.button("← Back", width="stretch"):
            st.session_state.portal = None
            st.rerun()


def admin_dashboard():
    st.title("🛡 Admin Dashboard")
    
    tab1 = st.container()
    
    # ================= DASHBOARD VIEW =================
    with tab1:

        # --- ADMIN SUMMARY CARDS ---
        with st.spinner("Loading Dashboard Summary..."):
            response = api.get("/admin/dashboard")
            if response.status_code == 200:
                dashboard = response.json()
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Teachers", dashboard.get("total_teachers", 0))
                c2.metric("Total Students", dashboard.get("total_students", 0))
                c3.metric("Total Feedback Submissions", dashboard.get("total_feedbacks", 0))
            else:
                st.toast("Unable to load dashboard summary", icon="⚠️")

        st.divider()

        # --- LOAD TEACHERS ---
        with st.spinner("Loading Teachers List..."):
            response = api.get("/admin/teachers")
            
            if response.status_code != 200:
                st.toast("Unable to load teachers", icon="⚠️")
                return

            data = response.json()
            teachers = data if isinstance(data, list) else data.get("teachers", [])

        if not teachers:
            st.info("No teachers found")
            return

        # --- TEACHER TABLE ---
        teacher_df = pd.DataFrame(teachers)
        st.subheader("Teacher List")
        st.dataframe(teacher_df, width="stretch")

        # --- TEACHER DROPDOWN ---
        teacher_map = {}
        for teacher in teachers:
            label = f"{teacher['teacher_id']} - {teacher['name']}"
            teacher_map[label] = teacher["teacher_id"]

        selected = st.selectbox(
            "Select Teacher",
            ["Select a teacher"] + list(teacher_map.keys())
        )

        # --- REPORT BUTTON ---
        if selected != "Select a teacher":
            teacher_id = teacher_map[selected]
            if st.button("View Report", width="stretch"):
                with st.spinner("Compiling Teacher Report..."):
                    response = api.get(f"/admin/teachers/{teacher_id}/report")
                    if response.status_code == 200:
                        st.session_state.admin_report = response.json()
                        st.toast("Report Generated Successfully", icon="📈")
                    else:
                        st.toast("Unable to load report", icon="⚠️")
        else:
            st.info("Select a teacher and click View Report")

        # --- REPORT DISPLAY ---
        if "admin_report" in st.session_state:
            report = st.session_state.admin_report

            if not isinstance(report, dict):
                st.error("Invalid report format")
                return

            teacher = report.get("teacher", {})
            summary = report.get("summary", {})
            distribution = report.get("distribution", {})
            questions = report.get("questions", [])
            analysis = report.get("question_analysis", [])
            performance = report.get("performance", {})
            remarks = report.get("remarks", [])

            st.divider()
            st.subheader("Teacher Information")

            c1, c2, c3 = st.columns(3)
            c1.metric("Teacher ID", teacher.get("teacher_id", "-"))
            c2.metric("Name", teacher.get("name", "-"))
            c3.metric("Department", teacher.get("department", "-"))

            st.divider()
            st.subheader("Summary")

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Questions", summary.get("total_questions", 0))
            c2.metric("Students", summary.get("students", 0))
            c3.metric("Responses", summary.get("responses", 0))
            c4.metric("Average Rating", f"{summary.get('average_rating', 0):.2f} ⭐")
            c5.metric("⚠ Needs Improvement", distribution.get("Needs Improvement", 0))
            
            st.divider()
            st.subheader("Teacher Questions")
            for q in questions:
                st.write(f"Q{q.get('question_no','')}. {q.get('question','')}")

            st.divider()
            st.subheader("📊 Advanced Analytics Dashboard")

            rating_order = ["Excellent", "Very Good", "Good", "Average", "Needs Improvement"]
            
            import plotly.graph_objects as go
            import uuid

            # --- ROW 1: GAUGE & DONUT ---
            dash_c1, dash_c2 = st.columns(2)
            
            with dash_c1:
                # GAUGE CHART
                avg_rating = summary.get('average_rating', 0)
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = avg_rating,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Average Rating"},
                    gauge = {
                        'axis': {'range': [None, 5]},
                        'bar': {'color': "#3B82F6"},
                        'steps' : [
                            {'range': [0, 2], 'color': "#EF553B"},
                            {'range': [2, 3.5], 'color': "#FFA15A"},
                            {'range': [3.5, 4.5], 'color': "#00CC96"},
                            {'range': [4.5, 5], 'color': "#636EFA"}
                        ],
                    }
                ))
                fig_gauge.update_layout(margin=dict(t=50, b=10, l=10, r=10), height=300)
                st.plotly_chart(fig_gauge, width="stretch", key=str(uuid.uuid4()))

            with dash_c2:
                # DONUT CHART
                if distribution:
                    dist_data = {r: distribution.get(r, 0) for r in rating_order if distribution.get(r, 0) > 0}
                    if dist_data:
                        chart = pd.DataFrame({
                            "Rating": list(dist_data.keys()),
                            "Count": list(dist_data.values())
                        })
                        fig_donut = px.pie(chart, values='Count', names='Rating', hole=0.4,
                                     color='Rating',
                                     color_discrete_map={
                                         "Excellent": "#00CC96",
                                         "Very Good": "#636EFA",
                                         "Good": "#AB63FA",
                                         "Average": "#FFA15A",
                                         "Needs Improvement": "#EF553B"
                                     })
                        fig_donut.update_traces(textposition='inside', textinfo='percent+label')
                        fig_donut.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, title="Rating Distribution")
                        st.plotly_chart(fig_donut, width="stretch", key=str(uuid.uuid4()))
            


            st.divider()
            st.subheader("📈 Detailed Breakdown (Horizontal Stacked Bar)")
            
            if analysis:
                q_labels = [f"Q{q.get('question_no', i+1)}" for i, q in enumerate(analysis)]
                heatmap_z = []
                for q in analysis:
                    heatmap_z.append([
                        q.get("Excellent", 0),
                        q.get("Very Good", 0),
                        q.get("Good", 0),
                        q.get("Average", 0),
                        q.get("Needs Improvement", 0)
                    ])
                    
                fig_stack = go.Figure()
                colors = ["#00CC96", "#636EFA", "#AB63FA", "#FFA15A", "#EF553B"]
                for i, rating in enumerate(rating_order):
                    fig_stack.add_trace(go.Bar(
                        y=q_labels,
                        x=[row[i] for row in heatmap_z],
                        name=rating,
                        orientation='h',
                        marker_color=colors[i]
                    ))
                fig_stack.update_layout(
                    barmode='stack',
                    yaxis={'categoryorder':'total ascending', 'autorange': 'reversed'},
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=max(300, len(q_labels)*30)
                )
                st.plotly_chart(fig_stack, width="stretch", key=str(uuid.uuid4()))

            st.divider()
            st.subheader("Performance Summary")
            best = performance.get("best_question", {})
            lowest = performance.get("lowest_question", {})
            col1, col2 = st.columns(2)
            with col1:
                st.success("🏆 Best Rated Question")
                st.write(best.get("question", "-"))
                st.metric("Rating", f"{best.get('score', 0):.2f} ⭐")
            with col2:
                st.warning("⚠ Lowest Rated Question")
                st.write(lowest.get("question", "-"))
                st.metric("Rating", f"{lowest.get('score', 0):.2f} ⭐")

            st.divider()
            st.subheader("Student Remarks")
            if remarks:
                html_content = '<div class="remarks-container">'
                for remark in remarks:
                    html_content += f'<div class="remark-card">{remark}</div>'
                html_content += '</div>'
                st.markdown(html_content, unsafe_allow_html=True)
            else:
                st.info("No remarks available")




def admin_portal():
    if st.session_state.get("admin_logged_in"):
        admin_dashboard()
    else:
        admin_login()