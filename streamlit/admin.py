import streamlit as st
import pandas as pd
from api import api
import plotly.express as px
from streamlit_option_menu import option_menu



def admin_login():
    st.title("🛡 Admin Portal")

    tab_login, tab_register = st.tabs(["🔑 Login", "📝 Register"])

    with tab_login:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Login", width="stretch"):
                response = api.post(
                    "/admin/login",
                    form_data={
                        "username": username,
                        "password": password
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    st.session_state.admin_logged_in = True
                    st.session_state.admin_id = data.get("admin_id")
                    st.session_state.admin_token = data.get("access_token")
                    st.toast("Login Successful", icon="✅")
                    st.rerun()
                else:
                    st.toast("Invalid Login", icon="❌")

        with col2:
            if st.button("← Back", width="stretch", key="back_login"):
                st.session_state.portal = None
                st.rerun()

    with tab_register:
        reg_username = st.text_input("New Username", key="reg_user")
        reg_password = st.text_input("New Password", type="password", key="reg_pass")
        st.info("Password must be at least 8 chars, contain an uppercase letter, a number, and a symbol (!@#$).")

        col3, col4 = st.columns(2)
        with col3:
            if st.button("Register", width="stretch"):
                response = api.post(
                    "/admin/register",
                    data={
                        "username": reg_username,
                        "password": reg_password
                    }
                )
                
                if response.status_code == 200:
                    st.toast("Admin Registered Successfully! You can now log in.", icon="✅")
                elif response.status_code == 422:
                    error_msg = response.json().get("detail", [{"msg": "Validation Error"}])[0].get("msg")
                    st.toast(f"Invalid format: {error_msg}", icon="❌")
                elif response.status_code == 400:
                    error_msg = response.json().get("detail", "Error")
                    st.toast(f"Registration Failed: {error_msg}", icon="❌")
                else:
                    st.toast("Registration Failed", icon="❌")

        with col4:
            if st.button("← Back", width="stretch", key="back_reg"):
                st.session_state.portal = None
                st.rerun()


def admin_dashboard():
    col1, col2 = st.columns([1, 8])
    with col1:
        st.image(r"C:\Users\rithik\.gemini\antigravity-ide\brain\d0ac98a0-c8c9-4226-999c-94ac8f7e484a\admin_portal_logo_1783791329906.png", width='stretch')
    with col2:
        st.title("Admin Dashboard")
    
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Create Teacher", "Edit Teacher", "Delete Teacher"],
        icons=["bar-chart-fill", "person-plus-fill", "pencil-fill", "trash-fill"],
        default_index=0,
        orientation="horizontal",
    )
    
    # Load teachers early as multiple tabs need them
    with st.spinner("Loading Teachers Data..."):
        response = api.get("/admin/teachers", token=st.session_state.admin_token)
        if response.status_code == 200:
            data = response.json()
            teachers = data if isinstance(data, list) else data.get("teachers", [])
        else:
            teachers = []
            
    teacher_map = {}
    for teacher in teachers:
        label = f"{teacher['teacher_id']} - {teacher['name']}"
        teacher_map[label] = teacher

    if selected == "Create Teacher":
        st.subheader("➕ Create New Teacher")
        with st.form("create_teacher_form"):
            new_id = st.text_input("Teacher ID")
            new_name = st.text_input("Full Name")
            new_dept = st.text_input("Department")
            new_email = st.text_input("Email")
            new_pass = st.text_input("Password", type="password")
            
            submit_btn = st.form_submit_button("Create Teacher", width='stretch')
            
            if submit_btn:
                if not new_id or not new_name or not new_email or not new_pass:
                    st.error("Please fill all required fields.")
                else:
                    payload = {
                        "teacher_id": new_id,
                        "name": new_name,
                        "department": new_dept,
                        "email": new_email,
                        "password": new_pass
                    }
                    resp = api.post("/admin/teachers", data=payload, token=st.session_state.admin_token)
                    if resp.status_code == 200:
                        st.success("Teacher created successfully!")
                        import time
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(f"Failed to create teacher: {resp.text}")

    elif selected == "Edit Teacher":
        st.subheader("✏️ Edit Teacher Credentials")
        if not teachers:
            st.info("No teachers available to edit.")
        else:
            selected_edit = st.selectbox("Select Teacher to Edit", ["Select a teacher"] + list(teacher_map.keys()))
            if selected_edit != "Select a teacher":
                t_data = teacher_map[selected_edit]
                with st.form("edit_teacher_form"):
                    edit_name = st.text_input("Full Name", value=t_data.get("name", ""))
                    edit_dept = st.text_input("Department", value=t_data.get("department", ""))
                    edit_email = st.text_input("Email", value=t_data.get("email", ""))
                    edit_pass = st.text_input("New Password (leave blank to keep current)", type="password")
                    
                    update_btn = st.form_submit_button("Save Changes", width='stretch')
                    if update_btn:
                        payload = {}
                        if edit_name: payload["name"] = edit_name
                        if edit_dept: payload["department"] = edit_dept
                        if edit_email: payload["email"] = edit_email
                        if edit_pass: payload["password"] = edit_pass
                        
                        resp = api.put(f"/admin/teachers/{t_data['teacher_id']}", data=payload, token=st.session_state.admin_token)
                        if resp.status_code == 200:
                            st.success("Teacher updated successfully!")
                            import time
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error(f"Failed to update teacher: {resp.text}")
                            
    elif selected == "Delete Teacher":
        st.subheader("🗑️ Delete Teacher")
        if not teachers:
            st.info("No teachers available to delete.")
        else:
            selected_del = st.selectbox("Select Teacher to Delete", ["Select a teacher"] + list(teacher_map.keys()))
            if selected_del != "Select a teacher":
                t_data = teacher_map[selected_del]
                st.warning(f"Are you sure you want to delete teacher {t_data['name']} ({t_data['teacher_id']})?")
                if st.button("Delete Teacher", type="primary"):
                    with st.spinner("Deleting teacher..."):
                        resp = api.delete(f"/admin/teachers/{t_data['teacher_id']}", token=st.session_state.admin_token)
                        if resp.status_code == 200:
                            st.success("Teacher deleted successfully!")
                            import time
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error(f"Failed to delete teacher: {resp.text}")
                        
    elif selected == "Dashboard":
        # ================= DASHBOARD VIEW =================


        # --- ADMIN SUMMARY CARDS ---
        with st.spinner("Loading Dashboard Summary..."):
            response = api.get("/admin/dashboard", token=st.session_state.admin_token)
            if response.status_code == 200:
                dashboard = response.json()
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Teachers", dashboard.get("total_teachers", 0))
                c2.metric("Total Students", dashboard.get("total_students", 0))
                c3.metric("Total Feedback Submissions", dashboard.get("total_feedbacks", 0))
            else:
                st.toast("Unable to load dashboard summary", icon="⚠️")

        st.divider()

        # --- TEACHER TABLE ---
        teacher_df = pd.DataFrame(teachers)
        st.subheader("Teacher List")
        st.dataframe(teacher_df, width="stretch")

        # --- TEACHER DROPDOWN ---
        selected_rep = st.selectbox(
            "Select Teacher for Report",
            ["Select a teacher"] + list(teacher_map.keys())
        )

        # --- REPORT BUTTON ---
        if selected_rep != "Select a teacher":
            teacher_id = teacher_map[selected_rep]["teacher_id"]
            if st.button("View Report", width="stretch"):
                with st.spinner("Compiling Teacher Report..."):
                    response = api.get(f"/admin/teachers/{teacher_id}/report", token=st.session_state.admin_token)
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

            # --- ROW 1: GAUGE & DONUTS ---
            dash_c1, dash_c2, dash_c3 = st.columns(3)
            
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
                        fig_donut.update_traces(textposition='inside', textinfo='percent+label', pull=[0.05]*len(dist_data))
                        fig_donut.update_layout(margin=dict(t=30, b=10, l=10, r=10), height=300, title="Rating Distribution", showlegend=False)
                        st.plotly_chart(fig_donut, width="stretch", key=str(uuid.uuid4()))

            with dash_c3:
                # Good vs Bad Donut Chart
                if distribution:
                    good = distribution.get("Excellent", 0) + distribution.get("Very Good", 0) + distribution.get("Good", 0)
                    bad = distribution.get("Average", 0) + distribution.get("Needs Improvement", 0)
                    if good > 0 or bad > 0:
                        gb_df = pd.DataFrame({"Category": ["Positive 🟢", "Negative 🔴"], "Count": [good, bad]})
                        fig_gb = px.pie(gb_df, values='Count', names='Category', hole=0.6,
                                        title="Positive vs Negative",
                                        color='Category',
                                        color_discrete_map={"Positive 🟢": "#00CC96", "Negative 🔴": "#EF553B"})
                        fig_gb.update_traces(textposition='inside', textinfo='percent')
                        fig_gb.update_layout(margin=dict(t=30, b=10, l=10, r=10), height=300, showlegend=True, 
                                             legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5))
                        st.plotly_chart(fig_gb, width='stretch', key=str(uuid.uuid4()))

            st.divider()

            # Performance Trends
            st.subheader("📈 Performance Trends Across Questions")
            
            trend_data = []
            for index, item in enumerate(analysis, start=1):
                total = sum(item.get(r, 0) for r in rating_order)
                if total > 0:
                    score = (5*item.get("Excellent", 0) + 4*item.get("Very Good", 0) + 
                             3*item.get("Good", 0) + 2*item.get("Average", 0) + 
                             1*item.get("Needs Improvement", 0)) / total
                else:
                    score = 0
                trend_data.append({"Question": f"Q{item.get('question_no', index)}", "Average Score": score})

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