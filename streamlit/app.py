import streamlit as st
import admin
import teacher
import student

# Set page config once at the entry point
st.set_page_config(
    page_title="Feedback Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a modern, sleek dark look
st.markdown("""
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }

    /* Elegant production-level background */
    .stApp {
        background-color: #0B0F19;
        background-image: 
            radial-gradient(at 0% 0%, rgba(30, 58, 138, 0.2) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(139, 92, 246, 0.15) 0px, transparent 50%),
            radial-gradient(at 100% 100%, rgba(16, 185, 129, 0.1) 0px, transparent 50%),
            radial-gradient(at 0% 100%, rgba(236, 72, 153, 0.1) 0px, transparent 50%);
        background-attachment: fixed;
    }
    
    /* Center the title */
    .title-wrapper {
        text-align: center;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .title-wrapper h1 {
        font-size: 3rem;
        font-weight: 800;
        color: #F8F9FA;
    }
    .title-wrapper p {
        font-size: 1.2rem;
        color: #94A3B8;
    }
    /* Global entrance animation for all content */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .stApp > header { background-color: transparent; }
    .block-container {
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Sleek Global Buttons */
    div.stButton > button {
        border-radius: 8px;
        transition: all 0.3s ease;
        border: 1px solid #334155;
        background: #1E293B;
        color: #F8F9FA;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.4);
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px -3px rgba(59, 130, 246, 0.4);
        border-color: #3B82F6;
        color: #60A5FA;
    }

    /* Primary Buttons (e.g. Login, Submit) */
    button[kind="primary"] {
        background: linear-gradient(135deg, #3B82F6, #2563EB) !important;
        border: none !important;
        color: white !important;
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.4) !important;
    }
    button[kind="primary"]:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.6) !important;
    }

    /* Floating Metric Cards */
    div[data-testid="metric-container"] {
        background: linear-gradient(145deg, #1E293B, #0F172A);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(59, 130, 246, 0.2);
        border-color: #3B82F6;
    }
    
    /* Gradient Headers */
    h1, h2, h3 {
        color: #F8F9FA !important;
    }
    h1 {
        background: linear-gradient(to right, #60A5FA, #A78BFA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Inputs */
    .stTextInput input, .stSelectbox div[data-baseweb="select"] {
        background-color: #0F172A !important;
        border-radius: 8px !important;
        border: 1px solid #334155 !important;
        color: white !important;
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }
    .stTextInput input:focus, .stSelectbox div[data-baseweb="select"]:focus-within {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.3) !important;
    }
    
    /* Tabs styling */
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        transition: all 0.3s ease;
    }
    button[data-baseweb="tab"]:hover {
        background-color: rgba(59, 130, 246, 0.1) !important;
        border-radius: 8px;
    }
    
    /* Global Remarks Grid Layout */
    .remarks-container {
        display: flex;
        flex-wrap: wrap;
        gap: 15px;
        margin-top: 10px;
    }
    
    .remark-card {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        backdrop-filter: blur(10px);
        border: 1px solid rgba(51, 65, 85, 0.5);
        border-top: 4px solid #3B82F6;
        padding: 15px 20px 20px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
        color: #E2E8F0;
        font-size: 1rem;
        line-height: 1.5;
        flex: 1 1 calc(33.333% - 15px);
        min-width: 250px;
        position: relative;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .remark-card::before {
        content: "❝";
        position: absolute;
        top: 5px;
        right: 15px;
        font-size: 3rem;
        color: #3B82F6;
        opacity: 0.15;
        font-family: serif;
    }

    .remark-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.2);
        border-top: 4px solid #60A5FA;
    }
    </style>
""", unsafe_allow_html=True)

# ================= SESSION STATE =================
def init_session():
    if "portal" not in st.session_state:
        st.session_state.portal = None

    # Admin
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False
        st.session_state.admin_id = None
        st.session_state.admin_token = None

    # Teacher
    if "teacher_logged_in" not in st.session_state:
        st.session_state.teacher_logged_in = False
        st.session_state.teacher_id = None
        st.session_state.teacher_token = None

    # Student
    if "student_logged_in" not in st.session_state:
        st.session_state.student_logged_in = False
        st.session_state.student_id = None

# ================= HOME =================
def home():
    st.markdown('''
        <style>
        @keyframes fadeInUp {
            0% { opacity: 0; transform: translateY(40px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes floatTitle {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }

        .title-wrapper {
            animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1);
        }
        
        .title-wrapper h1 {
            background: linear-gradient(to right, #60A5FA, #A78BFA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 4rem;
            animation: floatTitle 4s ease-in-out infinite;
        }

        /* Large Animated Portal Cards */
        div[data-testid="column"] div.stButton > button {
            height: 200px;
            font-size: 1.8rem;
            border-radius: 24px;
            background: linear-gradient(145deg, #1E293B, #0F172A);
            border: 2px solid #334155;
            color: #F8F9FA;
            box-shadow: 0 10px 25px rgba(0,0,0,0.4);
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            position: relative;
            overflow: hidden;
            animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) backwards;
        }
        
        /* Staggered animation for the 3 columns */
        div[data-testid="column"]:nth-child(1) div.stButton > button { animation-delay: 0.1s; }
        div[data-testid="column"]:nth-child(2) div.stButton > button { animation-delay: 0.2s; }
        div[data-testid="column"]:nth-child(3) div.stButton > button { animation-delay: 0.3s; }

        div[data-testid="column"] div.stButton > button::before {
            content: "";
            position: absolute;
            top: 0; left: -100%;
            width: 50%; height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.05), transparent);
            transform: skewX(-25deg);
            animation: shine 4s infinite;
        }

        @keyframes shine {
            0% { left: -100%; }
            20% { left: 200%; }
            100% { left: 200%; }
        }

        div[data-testid="column"] div.stButton > button:hover {
            transform: translateY(-12px) scale(1.02);
            box-shadow: 0 20px 40px rgba(59, 130, 246, 0.3);
            border-color: #60A5FA;
            color: #ffffff;
            background: linear-gradient(145deg, #1E3A8A, #0F172A);
        }
        </style>
        <div class="title-wrapper">
            <h1>🎓 Feedback Management System</h1>
            <p>Select your portal to get started</p>
        </div>
    ''', unsafe_allow_html=True)

    # Spacer
    st.write("")
    st.write("")
    
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🛡 Admin Portal", width="stretch", key="btn_admin"):
            st.session_state.portal = "admin"
            st.rerun()

    with col2:
        if st.button("👨‍🏫 Teacher Portal", width="stretch", key="btn_teacher"):
            st.session_state.portal = "teacher"
            st.rerun()

    with col3:
        if st.button("👨‍🎓 Student Portal", width="stretch", key="btn_student"):
            st.session_state.portal = "student"
            st.rerun()

# ================= SIDEBAR =================
def sidebar():
    with st.sidebar:
        st.title("🎓 Feedback System")
        st.divider()

        if st.session_state.portal:
            st.markdown(f"**Current Portal:** {st.session_state.portal.capitalize()}")
            
            if st.button("🏠 Home", width="stretch", type="secondary"):
                st.session_state.portal = None
                st.rerun()

            st.write("")
            if st.button("🚪 Logout", width="stretch", type="primary"):
                st.session_state.admin_logged_in = False
                st.session_state.admin_id = None
                st.session_state.admin_token = None

                st.session_state.teacher_logged_in = False
                st.session_state.teacher_id = None
                st.session_state.teacher_token = None

                st.session_state.student_logged_in = False
                st.session_state.student_id = None

                st.session_state.portal = None
                st.rerun()

# ================= ROUTER =================
def main():
    init_session()
    sidebar()

    if st.session_state.portal is None:
        home()
    elif st.session_state.portal == "admin":
        admin.admin_portal()
    elif st.session_state.portal == "teacher":
        teacher.teacher_portal()
    elif st.session_state.portal == "student":
        student.student_portal()


if __name__ == "__main__":
    main()