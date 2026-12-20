
import calendar
import requests
import pandas as pd
import streamlit as st

BASE_URL = "http://127.0.0.1:8000"

LOGIN_URL = f"{BASE_URL}/staff/login"
COMPLAINTS_URL = f"{BASE_URL}/staff/complaints"
UPDATE_URL = f"{BASE_URL}/staff/complaints/status"
HISTORY_URL = f"{BASE_URL}/staff/complaints"
STATS_URL = f"{BASE_URL}/staff/dashboard/stats"


st.set_page_config(
    page_title="Smart City Staff Dashboard",
    page_icon="🏙️",
    layout="wide"
)

st.title("🏙️ Smart City Staff Dashboard")
st.caption("Department Complaint Management System")


# =====================================
# SESSION STATE
# =====================================

if "staff_token" not in st.session_state:
    st.session_state.staff_token = None

if "staff_profile" not in st.session_state:
    st.session_state.staff_profile = None


# =====================================
# LOGIN FUNCTION
# =====================================

def login_staff(email, password):
    try:
        response = requests.post(
            LOGIN_URL,
            data={
                "username": email,
                "password": password
            },
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.exceptions.RequestException:
        st.error("Cannot connect to FastAPI server.")
        return None


# =====================================
# AUTHENTICATION HEADERS
# =====================================

def get_headers():
    return {
        "Authorization": f"Bearer {st.session_state.staff_token}"
    }


# =====================================
# HANDLE SESSION EXPIRY
# =====================================

def logout_expired_session():
    st.session_state.staff_token = None
    st.session_state.staff_profile = None

    st.error("Session expired. Please log in again.")

    st.rerun()


# =====================================
# FETCH COMPLAINTS
# =====================================

def fetch_complaints():

    try:
        response = requests.get(
            COMPLAINTS_URL,
            headers=get_headers(),
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        if response.status_code == 401:
            logout_expired_session()

        st.error(f"Request failed: {response.status_code}")

    except requests.exceptions.RequestException:
        st.error("Cannot connect to FastAPI server.")

    return None


# =====================================
# FETCH DEPARTMENT ANALYTICS
# =====================================

def fetch_dashboard_stats():

    try:
        response = requests.get(
            STATS_URL,
            headers=get_headers(),
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        if response.status_code == 401:
            logout_expired_session()

        st.warning(
            f"Unable to load department analytics. "
            f"Status code: {response.status_code}"
        )

    except requests.exceptions.RequestException:
        st.warning("Analytics service is unavailable.")

    return None


# =====================================
# UPDATE COMPLAINT
# =====================================

def update_complaint(
    complaint_number,
    new_status,
    remarks
):

    try:
        response = requests.put(
            UPDATE_URL,
            headers=get_headers(),
            json={
                "complaint_number": complaint_number,
                "new_status": new_status,
                "remarks": remarks
            },
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        if response.status_code == 401:
            logout_expired_session()

        try:
            st.error(
                response.json().get(
                    "detail",
                    "Update failed."
                )
            )
        except ValueError:
            st.error("Update failed.")

    except requests.exceptions.RequestException:
        st.error("Cannot connect to FastAPI server.")

    return None


# =====================================
# FETCH COMPLAINT STATUS HISTORY
# =====================================

def fetch_complaint_history(complaint_number):

    try:
        response = requests.get(
            f"{HISTORY_URL}/{complaint_number}/history",
            headers=get_headers(),
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        if response.status_code == 401:
            logout_expired_session()

        try:
            st.error(
                response.json().get(
                    "detail",
                    "Unable to retrieve complaint history."
                )
            )
        except ValueError:
            st.error("Unable to retrieve complaint history.")

    except requests.exceptions.RequestException:
        st.error("Cannot connect to FastAPI server.")

    return None


# =====================================
# DISPLAY DEPARTMENT ANALYTICS
# =====================================

def display_dashboard_analytics(stats):

    st.header("📊 Department Analytics")

    st.caption(
        "These statistics show complaints belonging "
        "to your department only."
    )

    if not stats or not stats.get("success"):
        st.warning("Analytics data is unavailable.")
        return

    status_counts = stats.get("status_counts", {})

    total = stats.get("total_complaints", 0)

    submitted = status_counts.get("submitted", 0)

    in_progress = status_counts.get("in_progress", 0)

    resolved = status_counts.get("resolved", 0)

    resolution_percentage = stats.get(
        "resolution_percentage",
        0
    )

    department_counts = stats.get(
        "department_counts",
        []
    )

    department_name = (
        department_counts[0]["department"]
        if department_counts
        else "Your Department"
    )

    st.subheader(department_name)

    # ---------------------------------
    # METRIC CARDS
    # ---------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Complaints",
        total
    )

    col2.metric(
        "Submitted",
        submitted
    )

    col3.metric(
        "In Progress",
        in_progress
    )

    col4.metric(
        "Resolved",
        resolved
    )

    col5.metric(
        "Resolution Rate",
        f"{resolution_percentage}%"
    )

    st.divider()

    # ---------------------------------
    # STATUS DISTRIBUTION
    # ---------------------------------

    st.subheader("Department Complaint Status")

    status_df = pd.DataFrame({
        "Status": [
            "Submitted",
            "In Progress",
            "Resolved"
        ],
        "Complaints": [
            submitted,
            in_progress,
            resolved
        ]
    })

    st.bar_chart(
        status_df.set_index("Status")
    )

    st.divider()

    # ---------------------------------
    # DEPARTMENT DISTRIBUTION
    # ---------------------------------

    st.subheader("Department Complaint Overview")

    if department_counts:

        department_df = pd.DataFrame(
            department_counts
        )

        department_df = department_df.rename(
            columns={
                "department": "Department",
                "complaints": "Complaints"
            }
        )

        st.bar_chart(
            department_df.set_index("Department")
        )

    else:
        st.info("No department data available.")

    st.divider()

    # ---------------------------------
    # MONTHLY COMPLAINT TREND
    # ---------------------------------

    st.subheader("Monthly Department Complaint Trend")

    monthly_counts = stats.get(
        "monthly_counts",
        []
    )

    if monthly_counts:

        monthly_data = []

        for item in monthly_counts:

            month_number = item["month"]

            month_name = calendar.month_name[
                month_number
            ]

            monthly_data.append({
                "Month": month_name,
                "Complaints": item["complaints"],
                "Month Number": month_number
            })

        monthly_df = pd.DataFrame(monthly_data)

        monthly_df = monthly_df.sort_values(
            "Month Number"
        )

        monthly_df = monthly_df.set_index("Month")

        st.bar_chart(
            monthly_df[["Complaints"]]
        )

    else:
        st.info("No monthly complaint data available.")


# =====================================
# COMPLAINT PROGRESS TRACKER
# =====================================

def display_complaint_progress(current_status):

    status_progress = {
        "submitted": 33,
        "in_progress": 66,
        "resolved": 100
    }

    progress_value = status_progress.get(
        current_status,
        0
    )

    st.markdown("### Complaint Progress")

    st.progress(progress_value)

    col1, col2, col3 = st.columns(3)

    with col1:

        if current_status in [
            "submitted",
            "in_progress",
            "resolved"
        ]:
            st.success("1. Submitted")
        else:
            st.write("1. Submitted")

    with col2:

        if current_status in [
            "in_progress",
            "resolved"
        ]:
            st.success("2. In Progress")
        else:
            st.info("2. In Progress")

    with col3:

        if current_status == "resolved":
            st.success("3. Resolved")
        else:
            st.write("3. Resolved")

    st.caption(
        f"Completion: {progress_value}%"
    )


# =====================================
# STAFF LOGIN
# =====================================

if st.session_state.staff_token is None:

    st.subheader("Staff Login")

    with st.form("staff_login_form"):

        email = st.text_input("Staff Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

    if login_button:

        if not email.strip() or not password:

            st.warning(
                "Please enter your email and password."
            )

        else:

            result = login_staff(email, password)

            if result:

                st.session_state.staff_token = (
                    result["access_token"]
                )

                st.session_state.staff_profile = (
                    result["staff"]
                )

                st.success("Login successful!")

                st.rerun()

            else:

                st.error("Invalid email or password.")


# =====================================
# STAFF DASHBOARD
# =====================================

else:

    profile = st.session_state.staff_profile

    st.success(
        f"Welcome, {profile['full_name']}"
    )

    st.write(
        f"Department ID: {profile['department_id']}"
    )

    if st.button("Logout"):

        st.session_state.staff_token = None
        st.session_state.staff_profile = None

        st.rerun()

    st.divider()

    # ---------------------------------
    # DEPARTMENT ANALYTICS
    # ---------------------------------

    stats = fetch_dashboard_stats()

    if stats:
        display_dashboard_analytics(stats)

    st.divider()

    # ---------------------------------
    # DEPARTMENT COMPLAINTS
    # ---------------------------------

    st.header("🏙️ Department Complaints")

    if st.button("Refresh Complaints"):
        st.rerun()

    data = fetch_complaints()

    if data and data.get("success"):

        complaints = data.get(
            "complaints",
            []
        )

        st.metric(
            "Total Department Complaints",
            data.get("total_complaints", 0)
        )

        if not complaints:

            st.info("No complaints available.")

        for index, complaint in enumerate(complaints):

            complaint_number = complaint[
                "complaint_number"
            ]

            with st.expander(
                f"{complaint['title']} | {complaint_number}"
            ):

                # -------------------------
                # COMPLAINT DETAILS
                # -------------------------

                st.markdown("### Complaint Details")

                st.write("**Description:**")

                st.write(
                    complaint["description"]
                )

                current_status = complaint["status"]

                st.write("**Current Status:**")

                st.write(
                    current_status.replace(
                        "_", " "
                    ).title()
                )

                st.write("**Created At:**")

                st.write(
                    complaint["created_at"]
                )

                # -------------------------
                # PROGRESS TRACKER
                # -------------------------

                display_complaint_progress(
                    current_status
                )

                st.divider()

                # -------------------------
                # STATUS HISTORY
                # -------------------------

                st.markdown(
                    "### Complaint Status History"
                )

                if st.button(
                    "View Status History",
                    key=f"history_{index}"
                ):

                    history_data = fetch_complaint_history(
                        complaint_number
                    )

                    if (
                        history_data
                        and history_data.get("success")
                    ):

                        history = history_data.get(
                            "history",
                            []
                        )

                        if history:

                            for record in history:

                                st.write(
                                    f"**Status:** "
                                    f"{record['status'].replace('_', ' ').title()}"
                                )

                                st.write(
                                    f"**Remarks:** "
                                    f"{record['remarks'] or 'No remarks'}"
                                )

                                st.write(
                                    f"**Updated At:** "
                                    f"{record['updated_at']}"
                                )

                                st.divider()

                        else:

                            st.info(
                                "No status history available."
                            )

                st.divider()

                # -------------------------
                # UPDATE STATUS
                # -------------------------

                st.markdown(
                    "### Update Complaint Status"
                )

                status_options = [
                    "submitted",
                    "in_progress",
                    "resolved"
                ]

                selected_status = st.selectbox(
                    "Select New Status",
                    status_options,
                    index=(
                        status_options.index(current_status)
                        if current_status in status_options
                        else 0
                    ),
                    format_func=lambda value: value.replace(
                        "_", " "
                    ).title(),
                    key=f"status_{index}"
                )

                remarks = st.text_area(
                    "Staff Remarks",
                    key=f"remarks_{index}"
                )

                if st.button(
                    "Update Complaint",
                    key=f"update_{index}"
                ):

                    if selected_status == current_status:

                        st.warning(
                            "Please select a different status."
                        )

                    else:

                        result = update_complaint(
                            complaint_number,
                            selected_status,
                            remarks
                        )

                        if result and result.get("success"):

                            st.success(
                                result["message"]
                            )

                            st.rerun()

    else:

        st.warning(
            "Unable to load department complaints."
        )
