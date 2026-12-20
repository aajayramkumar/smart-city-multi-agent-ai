
import uuid
import requests
import streamlit as st


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart City AI Assistant",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_URL = "http://127.0.0.1:8000"

API_URL = f"{BASE_URL}/chat"
DASHBOARD_URL = f"{BASE_URL}/dashboard/stats"

CITIZEN_REGISTER_URL = f"{BASE_URL}/citizen/register"
CITIZEN_LOGIN_URL = f"{BASE_URL}/citizen/login"
CITIZEN_PROFILE_URL = f"{BASE_URL}/citizen/me"
CITIZEN_COMPLAINTS_URL = f"{BASE_URL}/citizen/complaints"


# ==========================================
# SESSION STATE
# ==========================================

DEFAULTS = {
    "messages": [],
    "thread_id": str(uuid.uuid4()),
    "pending_prompt": None,
    "dashboard_data": None,
    "dashboard_error": None,
    "access_token": None,
    "citizen": None,
    "page": "Dashboard",
    "tracked_complaint": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# API HELPERS
# ==========================================

def get_api_error(error):

    message = str(error)

    response = getattr(error, "response", None)

    if response is not None:
        message += f"\nHTTP Status: {response.status_code}"

        try:
            detail = response.json().get("detail")
            if detail:
                message += f"\nDetails: {detail}"
        except ValueError:
            pass

    return message


def get_auth_headers():

    token = st.session_state.access_token

    if not token:
        return {}

    return {
        "Authorization": f"Bearer {token}"
    }


def api_get(url):

    response = requests.get(
        url,
        headers=get_auth_headers(),
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def api_post(url, payload):

    response = requests.post(
        url,
        json=payload,
        headers=get_auth_headers(),
        timeout=30
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# DASHBOARD DATA
# ==========================================

def fetch_dashboard_data():

    st.session_state.dashboard_error = None

    try:

        response = requests.get(
            DASHBOARD_URL,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        if data.get("success"):
            return data

        st.session_state.dashboard_error = (
            "API returned success=false."
        )

    except requests.exceptions.RequestException as error:

        st.session_state.dashboard_error = get_api_error(error)

    except ValueError as error:

        st.session_state.dashboard_error = str(error)

    return None


# ==========================================
# AUTHENTICATION
# ==========================================

def logout():

    st.session_state.access_token = None
    st.session_state.citizen = None
    st.session_state.tracked_complaint = None
    st.session_state.page = "Dashboard"

    st.rerun()


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* =====================================
   MAIN APPLICATION
===================================== */

.stApp {
    background: linear-gradient(135deg, #08111f, #101d32);
    color: #f1f5f9;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}


/* =====================================
   SIDEBAR
===================================== */

section[data-testid="stSidebar"] {
    background: #101d32 !important;
    border-right: 1px solid #263b55;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #ffffff !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #ffffff !important;
    font-weight: 700 !important;
}


/* =====================================
   NAVIGATION LABEL
===================================== */

section[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] label p {
    color: #ffffff !important;
    font-weight: 700 !important;
    font-size: 15px !important;
}


/* =====================================
   DROPDOWN - CHOOSE A SERVICE
===================================== */

section[data-testid="stSidebar"]
[data-testid="stSelectbox"]
div[data-baseweb="select"] > div {
    background-color: #192c43 !important;
    border: 2px solid #5cc8ff !important;
    border-radius: 10px !important;
    min-height: 48px !important;
}

section[data-testid="stSidebar"]
[data-testid="stSelectbox"]
div[data-baseweb="select"],
section[data-testid="stSidebar"]
[data-testid="stSelectbox"]
div[data-baseweb="select"] div,
section[data-testid="stSidebar"]
[data-testid="stSelectbox"]
div[data-baseweb="select"] span {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 700 !important;
}

section[data-testid="stSidebar"]
[data-testid="stSelectbox"] svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}


/* Dropdown options */

div[data-baseweb="popover"] {
    background-color: #192c43 !important;
}

div[data-baseweb="popover"] ul {
    background-color: #192c43 !important;
}

div[data-baseweb="popover"] li {
    background-color: #192c43 !important;
    color: #ffffff !important;
}

div[data-baseweb="popover"] li *,
div[data-baseweb="popover"] li span {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

div[data-baseweb="popover"] li:hover {
    background-color: #285078 !important;
}


/* =====================================
   SIDEBAR CAPTIONS
===================================== */

section[data-testid="stSidebar"]
[data-testid="stCaptionContainer"],
section[data-testid="stSidebar"]
[data-testid="stCaptionContainer"] p {
    color: #cbd5e1 !important;
}


/* =====================================
   AVAILABLE SERVICES
===================================== */

.available-services {
    background-color: #192c43 !important;
    border: 1px solid #365572;
    border-radius: 12px;
    padding: 15px 14px 5px 14px;
    margin-top: 10px;
    margin-bottom: 10px;
}

.available-services p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    opacity: 1 !important;
    margin: 0 0 15px 0 !important;
    line-height: 1.5 !important;
}


/* =====================================
   LOGIN STATUS
===================================== */

.login-status {
    background-color: #192c43 !important;
    border: 2px solid #5cc8ff !important;
    border-radius: 12px !important;
    padding: 18px !important;
    color: #ffffff !important;
    font-size: 16px !important;
    font-weight: 800 !important;
    text-align: center !important;
    margin-top: 8px;
    margin-bottom: 8px;
}

.login-status p {
    color: #ffffff !important;
    margin: 0 !important;
}


/* =====================================
   SIDEBAR BUTTONS
===================================== */

section[data-testid="stSidebar"] .stButton > button {
    background: linear-gradient(90deg, #0877c9, #078ba8) !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 16px !important;
    font-weight: 800 !important;
    border: 2px solid #5cc8ff !important;
    border-radius: 10px !important;
    min-height: 48px !important;
    text-shadow: 0 1px 2px #123047;
}

section[data-testid="stSidebar"] .stButton > button p,
section[data-testid="stSidebar"] .stButton > button span {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: linear-gradient(90deg, #1265aa, #087f98) !important;
    border: 2px solid #ffffff !important;
}


/* =====================================
   MAIN HEADER
===================================== */

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 5px;
}

.subtitle {
    color: #9fb2ca;
    font-size: 15px;
}


/* =====================================
   HERO SECTION
===================================== */

.hero {
    background: linear-gradient(120deg, #173b65, #155e75);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #347da0;
    margin-bottom: 25px;
}

.hero h2 {
    color: #ffffff !important;
    margin: 0;
    font-size: 27px;
}

.hero p {
    color: #d9efff !important;
    margin-top: 8px;
}


/* =====================================
   SERVICE CARDS
===================================== */

.service-card {
    background: #14243a;
    border: 1px solid #2c4562;
    border-radius: 15px;
    padding: 20px;
    min-height: 145px;
    margin-bottom: 12px;
}

.service-card h3 {
    color: #5cc8ff !important;
    font-size: 19px;
}

.service-card p {
    color: #bdcde0 !important;
    font-size: 13px;
}


/* =====================================
   DASHBOARD CARDS
===================================== */

.dashboard-card {
    background: #14243a;
    border: 1px solid #2c4562;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 10px;
}

.dashboard-card h3 {
    color: #9fb2ca !important;
    font-size: 14px;
    margin-bottom: 8px;
}

.dashboard-card h2 {
    color: #ffffff !important;
    font-size: 30px;
    margin: 0;
}


/* =====================================
   CHAT MESSAGES
===================================== */

div[data-testid="stChatMessage"] {
    background-color: #192c43 !important;
    border: 1px solid #3b5875 !important;
    border-radius: 15px !important;
    padding: 16px !important;
    margin-bottom: 12px;
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] span,
div[data-testid="stChatMessage"] li,
div[data-testid="stChatMessage"] strong,
div[data-testid="stChatMessage"] em,
div[data-testid="stChatMessage"] h1,
div[data-testid="stChatMessage"] h2,
div[data-testid="stChatMessage"] h3,
div[data-testid="stChatMessage"] h4 {
    color: #f1f5f9 !important;
}


/* =====================================
   CHAT INPUT
===================================== */

div[data-testid="stChatInput"] {
    background-color: #192c43 !important;
    border: 1px solid #3b82a8 !important;
    border-radius: 15px !important;
}

div[data-testid="stChatInput"] textarea {
    background-color: #192c43 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #5cc8ff !important;
}


/* =====================================
   BUTTONS
===================================== */

.stButton > button {
    background: linear-gradient(90deg, #1677c8, #0e9bb5);
    color: #ffffff !important;
    border: none;
    border-radius: 10px;
    padding: 10px 16px;
    font-weight: 600;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1265aa, #087f98);
    color: #ffffff !important;
    border: 1px solid #75d5ff;
}


/* =====================================
   INPUT FIELDS
===================================== */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #192c43 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

.stTextInput label,
.stTextArea label,
.stSelectbox label {
    color: #ffffff !important;
    font-weight: 600 !important;
}


/* =====================================
   DIVIDERS AND STATUS
===================================== */

hr {
    border-color: #2c4059;
}

.status {
    background: #123d36;
    color: #65e6bd !important;
    padding: 7px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: bold;
}


/* =====================================
   FOOTER
===================================== */

.footer {
    text-align: center;
    color: #8298b2;
    padding: 15px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🏙️ Smart City AI")

    st.caption("INTELLIGENT CITY SERVICES")

    st.divider()

    st.markdown("### 🧭 Navigation")

    pages = [
        "Dashboard",
        "Register Complaint",
        "My Complaints",
        "Track Complaint",
        "AI Assistance",
        "Account"
    ]

    selected_page = st.selectbox(
        "Choose a service",
        pages,
        index=pages.index(st.session_state.page)
        if st.session_state.page in pages else 0
    )

    st.session_state.page = selected_page

    st.divider()

    if st.session_state.citizen:

        st.success(
            f"Logged in as {st.session_state.citizen['full_name']}"
        )

        st.caption(st.session_state.citizen["email"])

        if st.button("Logout", use_container_width=True):
            logout()

    else:

        st.markdown(
            '<div class="login-status">'
            'You are not logged in.'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button("Login / Register", use_container_width=True):
            st.session_state.page = "Account"
            st.rerun()

    st.divider()

    st.markdown("### 🛠️ Available Services")

    st.markdown("""
    <div class="available-services">
        <p>📊 City Dashboard</p>
        <p>📌 Register Complaint</p>
        <p>🔍 Track Complaint</p>
        <p>📋 My Complaints</p>
        <p>🏢 Department Information</p>
        <p>💬 AI Assistance</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### ⚙️ Conversation Settings")

    if st.button("🗑️ Clear Conversation", use_container_width=True):

        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.pending_prompt = None

        st.rerun()

    st.divider()

    st.caption("Powered by Multi-Agent AI")
    st.caption("FastAPI • LangGraph • PostgreSQL")


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🏙️ Smart City AI Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent digital assistant for smarter city services.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">
    <h2>Welcome to the Future of Smart Cities ✨</h2>
    <p>
        Access city services, register civic complaints,
        and track your service requests securely.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# ACCOUNT PAGE
# ==========================================

if st.session_state.page == "Account":

    st.markdown("## 👤 Citizen Account")

    if st.session_state.citizen:

        st.success("You are already logged in.")

        st.write(
            f"**Name:** {st.session_state.citizen['full_name']}"
        )

        st.write(
            f"**Email:** {st.session_state.citizen['email']}"
        )

        if st.button("Logout"):
            logout()

    else:

        login_tab, register_tab = st.tabs([
            "Login",
            "Create Account"
        ])

        with login_tab:

            st.markdown("### Citizen Login")

            with st.form("citizen_login_form"):

                email = st.text_input("Email")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_submit = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

            if login_submit:

                if not email.strip() or not password:
                    st.error("Please enter your email and password.")

                else:

                    try:

                        response = requests.post(
                            CITIZEN_LOGIN_URL,
                            data={
                                "username": email.strip(),
                                "password": password
                            },
                            timeout=20
                        )

                        response.raise_for_status()

                        result = response.json()

                        st.session_state.access_token = (
                            result["access_token"]
                        )

                        st.session_state.citizen = result["citizen"]

                        st.success("Login successful!")

                        st.session_state.page = "Dashboard"

                        st.rerun()

                    except requests.exceptions.RequestException as error:

                        st.error(get_api_error(error))

                    except (KeyError, ValueError):

                        st.error("Invalid login response from server.")

        with register_tab:

            st.markdown("### Create Citizen Account")

            with st.form("citizen_register_form"):

                full_name = st.text_input("Full Name")

                email = st.text_input("Email Address")

                password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_submit = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

            if register_submit:

                if not full_name.strip() or not email.strip():
                    st.error("Please complete all required fields.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")

                else:

                    try:

                        result = requests.post(
                            CITIZEN_REGISTER_URL,
                            json={
                                "full_name": full_name.strip(),
                                "email": email.strip(),
                                "password": password
                            },
                            timeout=20
                        )

                        result.raise_for_status()

                        st.success(
                            "Account created successfully! "
                            "Please log in."
                        )

                    except requests.exceptions.RequestException as error:

                        st.error(get_api_error(error))


# ==========================================
# DASHBOARD PAGE
# ==========================================

elif st.session_state.page == "Dashboard":

    st.markdown("## 📊 Citizen Dashboard")

    st.caption(
        "Live overview of complaints registered across city departments."
    )

    refresh_col, info_col = st.columns([1, 3])

    with refresh_col:

        if st.button("🔄 Refresh Dashboard", use_container_width=True):

            st.session_state.dashboard_data = fetch_dashboard_data()

    with info_col:

        st.caption("Statistics are retrieved directly from PostgreSQL.")

    if st.session_state.dashboard_data is None:
        st.session_state.dashboard_data = fetch_dashboard_data()

    dashboard_data = st.session_state.dashboard_data

    if dashboard_data:

        status_counts = dashboard_data.get("status_counts", {})

        total_col, submitted_col, progress_col, resolved_col = (
            st.columns(4)
        )

        with total_col:

            st.markdown(f"""
            <div class="dashboard-card">
                <h3>📋 Total Complaints</h3>
                <h2>{dashboard_data.get("total_complaints", 0)}</h2>
            </div>
            """, unsafe_allow_html=True)

        with submitted_col:

            st.markdown(f"""
            <div class="dashboard-card">
                <h3>📨 Submitted</h3>
                <h2>{status_counts.get("submitted", 0)}</h2>
            </div>
            """, unsafe_allow_html=True)

        with progress_col:

            st.markdown(f"""
            <div class="dashboard-card">
                <h3>🔄 In Progress</h3>
                <h2>{status_counts.get("in_progress", 0)}</h2>
            </div>
            """, unsafe_allow_html=True)

        with resolved_col:

            st.markdown(f"""
            <div class="dashboard-card">
                <h3>✅ Resolved</h3>
                <h2>{status_counts.get("resolved", 0)}</h2>
            </div>
            """, unsafe_allow_html=True)

        st.write("")

        st.markdown("### 🏢 Department-wise Complaints")

        department_data = dashboard_data.get(
            "department_counts", []
        )

        if department_data:

            department_chart_data = {
                item["department"]: item["complaints"]
                for item in department_data
            }

            st.bar_chart(
                department_chart_data,
                horizontal=True
            )

        else:

            st.info("No department complaint data available.")

        st.markdown("### 📅 Monthly Complaint Trend")

        monthly_data = dashboard_data.get("monthly_counts", [])

        month_names = [
            "January", "February", "March",
            "April", "May", "June",
            "July", "August", "September",
            "October", "November", "December"
        ]

        if monthly_data:

            monthly_chart_data = {
                month_names[item["month"] - 1]: item["complaints"]
                for item in monthly_data
                if 1 <= item["month"] <= 12
            }

            st.line_chart(monthly_chart_data)

        else:

            st.info("No monthly complaint data available yet.")

    else:

        st.warning("Dashboard statistics are unavailable.")

        if st.session_state.dashboard_error:
            st.error(st.session_state.dashboard_error)


# ==========================================
# REGISTER COMPLAINT PAGE
# ==========================================

elif st.session_state.page == "Register Complaint":

    st.markdown("## 📌 Register a Complaint")

    if not st.session_state.citizen:

        st.warning(
            "Please log in to your citizen account before "
            "registering a complaint."
        )

        if st.button("Go to Login"):
            st.session_state.page = "Account"
            st.rerun()

    else:

        st.info(
            f"Registering as: {st.session_state.citizen['full_name']}"
        )

        with st.form("complaint_registration_form"):

            phone = st.text_input(
                "Mobile Number",
                max_chars=10,
                placeholder="Enter 10-digit mobile number"
            )

            department = st.text_input(
                "Department Name",
                placeholder="Example: Water Department"
            )

            title = st.text_input(
                "Complaint Title",
                max_chars=200
            )

            description = st.text_area(
                "Complaint Description",
                max_chars=2000
            )

            submit_complaint = st.form_submit_button(
                "Submit Complaint",
                use_container_width=True
            )

        if submit_complaint:

            if not phone.isdigit() or len(phone) != 10:
                st.error("Enter a valid 10-digit mobile number.")

            elif not department.strip():
                st.error("Enter the department name.")

            elif not title.strip():
                st.error("Enter a complaint title.")

            elif not description.strip():
                st.error("Enter the complaint description.")

            else:

                try:

                    result = api_post(
                        CITIZEN_COMPLAINTS_URL,
                        {
                            "phone": phone,
                            "department_name": department.strip(),
                            "title": title.strip(),
                            "description": description.strip(),
                            "idempotency_key": str(uuid.uuid4())
                        }
                    )

                    if result.get("success"):

                        st.success(
                            "Complaint registered successfully!"
                        )

                        st.markdown(
                            f"**Complaint Number:** "
                            f"`{result.get('complaint_number')}`"
                        )

                        st.info(
                            "Save your complaint number for future reference."
                        )

                    else:

                        st.error(
                            result.get(
                                "message",
                                "Complaint registration failed."
                            )
                        )

                except requests.exceptions.RequestException as error:

                    st.error(get_api_error(error))


# ==========================================
# MY COMPLAINTS PAGE
# ==========================================

elif st.session_state.page == "My Complaints":

    st.markdown("## 📋 My Complaints")

    if not st.session_state.citizen:

        st.warning("Please log in to view your complaints.")

        if st.button("Go to Login"):
            st.session_state.page = "Account"
            st.rerun()

    else:

        if st.button("🔄 Refresh My Complaints"):

            st.session_state.tracked_complaint = None

        try:

            result = api_get(CITIZEN_COMPLAINTS_URL)

            complaints = result.get("complaints", [])

            st.metric(
                "Total Complaints",
                result.get("total_complaints", 0)
            )

            if complaints:

                for complaint in complaints:

                    with st.expander(
                        f"{complaint['complaint_number']} - "
                        f"{complaint['title']}"
                    ):

                        st.write(
                            f"**Department:** {complaint['department']}"
                        )

                        st.write(
                            f"**Description:** {complaint['description']}"
                        )

                        st.write(
                            f"**Status:** {complaint['status'].replace('_', ' ').title()}"
                        )

                        st.write(
                            f"**Created:** {complaint['created_at']}"
                        )

                        if st.button(
                            "Track This Complaint",
                            key=f"track_{complaint['complaint_number']}"
                        ):

                            st.session_state.track_number = (
                                complaint["complaint_number"]
                            )

                            st.session_state.page = "Track Complaint"

                            st.rerun()

            else:

                st.info("You have not registered any complaints yet.")

        except requests.exceptions.RequestException as error:

            st.error(get_api_error(error))


# ==========================================
# TRACK COMPLAINT PAGE
# ==========================================

elif st.session_state.page == "Track Complaint":

    st.markdown("## 🔍 Track Your Complaint")

    if not st.session_state.citizen:

        st.warning("Please log in to track your complaint.")

        if st.button("Go to Login"):
            st.session_state.page = "Account"
            st.rerun()

    else:

        complaint_number = st.text_input(
            "Enter Complaint Number",
            value=st.session_state.get("track_number", ""),
            placeholder="Example: SC-20261220144347844961"
        )

        if st.button("Track Complaint", use_container_width=True):

            if not complaint_number.strip():

                st.error("Please enter your complaint number.")

            else:

                try:

                    result = api_get(
                        f"{CITIZEN_COMPLAINTS_URL}/"
                        f"{complaint_number.strip()}"
                    )

                    st.session_state.tracked_complaint = result

                except requests.exceptions.RequestException as error:

                    st.session_state.tracked_complaint = None

                    st.error(get_api_error(error))

        result = st.session_state.tracked_complaint

        if result:

            st.success("Complaint details retrieved successfully.")

            st.markdown(
                f"**Complaint Number:** `{result['complaint_number']}`"
            )

            st.markdown(f"**Title:** {result['title']}")

            st.markdown(f"**Department:** {result['department']}")

            st.markdown(
                f"**Current Status:** "
                f"{result['current_status'].replace('_', ' ').title()}"
            )

            st.markdown("### 📜 Status History")

            history = result.get("status_history", [])

            if history:

                for item in history:

                    st.markdown(
                        f"**{item['status'].replace('_', ' ').title()}**"
                    )

                    st.write(
                        f"Remarks: {item.get('remarks') or 'No remarks'}"
                    )

                    st.caption(
                        f"Updated: {item['updated_at']}"
                    )

                    st.divider()

            else:

                st.info("No status history available.")


# ==========================================
# AI ASSISTANCE PAGE
# ==========================================

elif st.session_state.page == "AI Assistance":

    st.markdown("## 💬 Chat with Smart City AI")

    st.caption(
        "Ask questions about city departments and civic services."
    )

    st.info(
        "For private complaint registration and tracking, "
        "use the authenticated complaint services."
    )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Type your message here..."
    )

    if st.session_state.pending_prompt:

        user_input = st.session_state.pending_prompt

        st.session_state.pending_prompt = None

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("🤖 Smart City AI is thinking..."):

                try:

                    response = requests.post(
                        API_URL,
                        json={
                            "user_message": user_input,
                            "thread_id": st.session_state.thread_id
                        },
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    assistant_response = result.get(
                        "response",
                        "Sorry, I could not generate a response."
                    )

                except requests.exceptions.ConnectionError:

                    assistant_response = (
                        "⚠️ Backend connection failed."
                    )

                except requests.exceptions.Timeout:

                    assistant_response = (
                        "⏳ The request took too long. Please try again."
                    )

                except requests.exceptions.RequestException as error:

                    assistant_response = (
                        "⚠️ Server request failed.\n\n"
                        f"{get_api_error(error)}"
                    )

                except ValueError:

                    assistant_response = (
                        "⚠️ The backend returned an invalid response."
                    )

                st.markdown(assistant_response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_response
        })


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
    🏙️ Smart City AI Assistant |
    Built with Python, LangGraph, FastAPI & Streamlit
</div>
""", unsafe_allow_html=True)
