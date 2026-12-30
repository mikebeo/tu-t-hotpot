
import streamlit as st
from database.init_db import init_db
from backend.auth import ensure_admin, login, logout
from frontend.dashboard import render_dashboard
from frontend.pos import render_pos
from frontend.tables import render_tables
from frontend.kitchen import render_kitchen
from frontend.menu_management import render_menu
from frontend.reports import render_reports
from frontend.customer import render_customer
from chatbot.assistant import render_chatbot

st.set_page_config(
    page_title="HOTPOT MENU",
    page_icon="🍲",
    layout="wide"
)

init_db()
ensure_admin()

# GLOBAL THEME
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif !important;
}

/* MAIN BACKGROUND */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #FFF8ED !important;
    color: #30251F !important;
}

/* GENERAL TEXT */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp p,
.stApp label,
.stApp li,
.stApp [data-testid="stMarkdownContainer"] {
    color: #30251F;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background-color: #263D32 !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #FFFFFF !important;
}

/* SIDEBAR INPUTS */
section[data-testid="stSidebar"] input {
    background-color: #FFFFFF !important;
    color: #30251F !important;
    border: 1px solid #D6CBB8 !important;
}

section[data-testid="stSidebar"] input::placeholder {
    color: #8B8175 !important;
}

/* EXPANDER */
[data-testid="stExpander"] {
    border: 1px solid #D6CBB8 !important;
    border-radius: 10px !important;
}

/* INPUT FIELDS */
.stApp input,
.stApp textarea {
    background-color: #FFFFFF !important;
    color: #30251F !important;
    border: 1px solid #C8BBA8 !important;
}

/* SELECT BOX */
.stApp [data-baseweb="select"] {
    background-color: #FFFFFF !important;
    color: #30251F !important;
}

.stApp [data-baseweb="select"] * {
    color: #30251F !important;
}

/* BUTTONS */
.stApp button {
    background-color: #176B50 !important;
    color: #FFFFFF !important;
    border: 1px solid #176B50 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

.stApp button * {
    color: #FFFFFF !important;
}

/* METRICS */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E7DDCC !important;
    padding: 14px !important;
    border-radius: 14px !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #30251F !important;
}

/* CARDS AND CONTAINERS */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #E2D5C2 !important;
}

/* CAPTIONS */
.stApp [data-testid="stCaptionContainer"],
.stApp small {
    color: #66564B !important;
}

/* DIVIDERS */
hr {
    border-color: #D9CCBA !important;
}

/* ALERTS */
[data-testid="stAlert"] {
    border-radius: 10px !important;
}

/* CHATBOT */
.st-key-hotpot_chat_widget {
    background-color: #FFF8ED !important;
    color: #30251F !important;
}
</style>
""", unsafe_allow_html=True)


if "user" not in st.session_state:
    st.session_state.user = None


# CUSTOMER AREA - NO LOGIN REQUIRED
if not st.session_state.user:

    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:15px 0;">
            <h1 style="color:#FFFFFF !important;">火锅</h1>
            <h2 style="color:#FFFFFF !important;">HOTPOT MENU</h2>
            <p style="color:#E9DCC5 !important;">
                ASIAN RESTAURANT
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        with st.expander("🔐 Đăng nhập Admin"):
            with st.form("admin_login"):
                username = st.text_input("Tên đăng nhập")
                password = st.text_input(
                    "Mật khẩu",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Đăng nhập",
                    use_container_width=True
                )

                if submitted:
                    user = login(username.strip(), password)

                    if user:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error("Sai tên đăng nhập hoặc mật khẩu.")

    render_customer()
    st.stop()


# ADMIN AND STAFF AREA
user = st.session_state.user

with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:15px 0;">
        <h1 style="color:#FFFFFF !important;">火锅</h1>
        <h2 style="color:#FFFFFF !important;">HOTPOT MENU</h2>
        <p style="color:#E9DCC5 !important;">
            ASIAN RESTAURANT SYSTEM
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.write(f"Xin chào, **{user['full_name']}**")
    st.caption(f"Vai trò: {user['role']}")

    pages = [
        "Dashboard",
        "POS – Gọi món",
        "Quản lý bàn",
        "Màn hình bếp",
        "Quản lý menu",
        "Báo cáo",
        "AI Assistant"
    ]

    if user["role"] == "Staff":
        pages = [
            "POS – Gọi món",
            "Quản lý bàn",
            "Màn hình bếp",
            "AI Assistant"
        ]

    page = st.radio(
        "ĐIỀU HƯỚNG",
        pages,
        label_visibility="collapsed"
    )

    st.divider()

    if st.button("Đăng xuất", use_container_width=True):
        logout()
        st.rerun()


if page == "Dashboard":
    render_dashboard()
elif page == "POS – Gọi món":
    render_pos(user)
elif page == "Quản lý bàn":
    render_tables(user)
elif page == "Màn hình bếp":
    render_kitchen(user)
elif page == "Quản lý menu":
    render_menu(user)
elif page == "Báo cáo":
    render_reports(user)
elif page == "AI Assistant":
    render_chatbot()
