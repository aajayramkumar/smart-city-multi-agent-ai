import calendar
import requests
import pandas as pd
import streamlit as st

BASE_URL = "http://127.0.0.1:8000"

LOGIN_URL = f"{BASE_URL}/admin/login"
PROFILE_URL = f"{BASE_URL}/admin/me"
STATS_URL = f"{BASE_URL}/admin/dashboard/stats"
DEPARTMENTS_URL = f"{BASE_URL}/admin/departments"
STAFF_URL = f"{BASE_URL}/admin/staff"
COMPLAINTS_URL = f"{BASE_URL}/admin/complaints"


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Smart City Admin Dashboard",
    page_icon="🏙️",
    layout="wide"
)

st.title("Smart City Admin Dashboard")
st.caption("City-wide Complaint Monitoring and Management")


# =====================================
# SESSION STATE
# =====================================

if "admin_token" not in st.session_state:
    st.session_state.admin_token = None

if "admin_profile" not in st.session_state:
    st.session_state.admin_profile = None


# =====================================
# ADMIN LOGIN
# =====================================

def login_admin(email, password):
    try:
        response = requests.post(
            LOGIN_URL,
            data={"username": email, "password": password},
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
        "Authorization": f"Bearer {st.session_state.admin_token}"
    }


# =====================================
# SESSION EXPIRY
# =====================================

def logout_expired_session():
    st.session_state.admin_token = None
    st.session_state.admin_profile = None
    st.error("Admin session expired. Please log in again.")
    st.rerun()


# =====================================
# COMMON API GET FUNCTION
# =====================================

def fetch_data(url, error_message):
    try:
        response = requests.get(
            url,
            headers=get_headers(),
            timeout=15
        )

        if response.status_code == 200:
            return response.json()

        if response.status_code == 401:
            logout_expired_session()

        st.error(f"{error_message} Status code: {response.status_code}")

    except requests.exceptions.RequestException:
        st.error("Cannot connect to FastAPI server.")

    return None


# =====================================
# COMMON API CREATE / UPDATE FUNCTION
# =====================================

def send_admin_request(method, url, payload):
    try:
        response = requests.request(
            method,
            url,
            json=payload,
            headers=get_headers(),
            timeout=15
        )

        if response.status_code == 401:
            logout_expired_session()

        if response.ok:
            return response.json()

        try:
            error_detail = response.json().get("detail", "Request failed.")
        except ValueError:
            error_detail = "Request failed."

        st.error(f"{error_detail} (Status: {response.status_code})")
        return None

    except requests.exceptions.RequestException:
        st.error("Cannot connect to FastAPI server.")
        return None


def send_staff_request(method, url, payload):
    return send_admin_request(method, url, payload)


def send_department_request(method, url, payload):
    return send_admin_request(method, url, payload)


# =====================================
# FETCH ADMIN DATA
# =====================================

def fetch_admin_profile():
    return fetch_data(PROFILE_URL, "Unable to load admin profile.")


def fetch_dashboard_stats():
    return fetch_data(STATS_URL, "Unable to load city analytics.")


def fetch_departments():
    return fetch_data(DEPARTMENTS_URL, "Unable to load departments.")


def fetch_staff():
    return fetch_data(STAFF_URL, "Unable to load staff members.")


def fetch_complaints():
    return fetch_data(COMPLAINTS_URL, "Unable to load complaints.")


# =====================================
# DISPLAY CITY ANALYTICS
# =====================================

def display_city_analytics(stats):
    st.header("City-wide Analytics")

    if not stats or not stats.get("success"):
        st.warning("City analytics are unavailable.")
        return

    status_counts = stats.get("status_counts", {})
    total = stats.get("total_complaints", 0)
    submitted = status_counts.get("submitted", 0)
    in_progress = status_counts.get("in_progress", 0)
    resolved = status_counts.get("resolved", 0)
    resolution_rate = stats.get("resolution_percentage", 0)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Complaints", total)
    col2.metric("Submitted", submitted)
    col3.metric("In Progress", in_progress)
    col4.metric("Resolved", resolved)
    col5.metric("Resolution Rate", f"{resolution_rate}%")

    st.divider()
    st.subheader("Complaint Status Distribution")

    status_df = pd.DataFrame({
        "Status": ["Submitted", "In Progress", "Resolved"],
        "Complaints": [submitted, in_progress, resolved]
    })
    st.bar_chart(status_df.set_index("Status"))

    st.divider()
    st.subheader("Department Performance Comparison")

    department_counts = stats.get("department_counts", [])
    if department_counts:
        department_df = pd.DataFrame(department_counts).rename(
            columns={
                "department": "Department",
                "complaints": "Complaints"
            }
        )
        st.bar_chart(department_df.set_index("Department"))
        st.dataframe(
            department_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No department performance data available.")

    st.divider()
    st.subheader("Monthly Complaint Trend")

    monthly_counts = stats.get("monthly_counts", [])
    if monthly_counts:
        monthly_data = []
        for item in monthly_counts:
            month_number = item["month"]
            monthly_data.append({
                "Month": calendar.month_name[month_number],
                "Complaints": item["complaints"],
                "Month Number": month_number
            })

        monthly_df = pd.DataFrame(monthly_data).sort_values("Month Number")
        st.line_chart(monthly_df.set_index("Month")[["Complaints"]])
    else:
        st.info("No monthly complaint data available.")


# =====================================
# DISPLAY DEPARTMENT DETAILS + MANAGEMENT
# =====================================

def display_departments(data):
    st.header("Department Management")

    if not data or not data.get("success"):
        st.warning("Unable to retrieve departments.")
        return

    departments = data.get("departments", [])
    active_departments = [
        department for department in departments
        if department.get("is_active", True)
    ]
    inactive_count = len(departments) - len(active_departments)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Departments", len(departments))
    col2.metric("Active Departments", len(active_departments))
    col3.metric("Inactive Departments", inactive_count)

    if departments:
        department_df = pd.DataFrame(departments).rename(
            columns={
                "id": "Department ID",
                "name": "Department Name",
                "description": "Description",
                "is_active": "Active"
            }
        )
        display_columns = [
            "Department ID", "Department Name", "Description", "Active"
        ]
        department_df = department_df[
            [column for column in display_columns if column in department_df.columns]
        ]
        st.dataframe(
            department_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No departments found.")

    st.divider()
    st.subheader("Add New Department")

    with st.form("add_department_form", clear_on_submit=True):
        new_name = st.text_input("Department Name")
        new_description = st.text_area("Description")
        add_button = st.form_submit_button(
            "Create Department",
            use_container_width=True
        )

    if add_button:
        if not new_name.strip():
            st.warning("Please enter a department name.")
        else:
            result = send_department_request(
                "POST",
                DEPARTMENTS_URL,
                {
                    "name": new_name.strip(),
                    "description": new_description.strip() or None
                }
            )
            if result:
                st.success("Department created successfully.")
                st.rerun()

    st.divider()
    st.subheader("Edit Department Details")

    if departments:
        department_options = {
            f'{department["id"]} - {department["name"]}': department
            for department in departments
        }
        selected_label = st.selectbox(
            "Select department to edit",
            list(department_options.keys()),
            key="edit_department_selection"
        )
        selected_department = department_options[selected_label]

        with st.form("edit_department_form"):
            edit_name = st.text_input(
                "Department Name",
                value=selected_department.get("name", "")
            )
            edit_description = st.text_area(
                "Description",
                value=selected_department.get("description") or ""
            )
            update_button = st.form_submit_button(
                "Update Department",
                use_container_width=True
            )

        if update_button:
            if not edit_name.strip():
                st.warning("Department name cannot be empty.")
            else:
                department_id = selected_department["id"]
                result = send_department_request(
                    "PUT",
                    f"{DEPARTMENTS_URL}/{department_id}",
                    {
                        "name": edit_name.strip(),
                        "description": edit_description.strip() or None
                    }
                )
                if result:
                    st.success("Department details updated successfully.")
                    st.rerun()
    else:
        st.info("Add a department before using the edit option.")

    st.divider()
    st.subheader("Activate / Deactivate Department")

    if departments:
        status_options = {
            f'{department["id"]} - {department["name"]}': department
            for department in departments
        }
        status_label = st.selectbox(
            "Select department",
            list(status_options.keys()),
            key="department_status_selection"
        )
        selected_status_department = status_options[status_label]
        department_id = selected_status_department["id"]
        is_active = selected_status_department.get("is_active", True)

        if is_active:
            st.success("Current status: Active")
            if st.button(
                "Deactivate Selected Department",
                key="deactivate_department_button",
                use_container_width=True
            ):
                result = send_department_request(
                    "PATCH",
                    f"{DEPARTMENTS_URL}/{department_id}/status",
                    {"is_active": False}
                )
                if result:
                    st.success("Department deactivated successfully.")
                    st.rerun()
        else:
            st.warning("Current status: Inactive")
            if st.button(
                "Activate Selected Department",
                key="activate_department_button",
                use_container_width=True
            ):
                result = send_department_request(
                    "PATCH",
                    f"{DEPARTMENTS_URL}/{department_id}/status",
                    {"is_active": True}
                )
                if result:
                    st.success("Department activated successfully.")
                    st.rerun()


# =====================================
# DISPLAY STAFF DETAILS + MANAGEMENT
# =====================================

def display_staff(data, departments_data):
    st.header("Staff Management")

    if not data or not data.get("success"):
        st.warning("Unable to retrieve staff details.")
        return

    staff_members = data.get("staff", [])
    departments = []
    if departments_data and departments_data.get("success"):
        departments = departments_data.get("departments", [])

    active_departments = [
        department for department in departments
        if department.get("is_active", True)
    ]
    department_map = {
        department["id"]: department["name"]
        for department in departments
    }
    active_department_map = {
        department["id"]: department["name"]
        for department in active_departments
    }
    department_names = list(active_department_map.values())
    department_ids_by_name = {
        name: department_id
        for department_id, name in active_department_map.items()
    }

    active_staff = sum(
        1 for member in staff_members if member.get("is_active")
    )
    inactive_staff = len(staff_members) - active_staff

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Staff", len(staff_members))
    col2.metric("Active Staff", active_staff)
    col3.metric("Inactive Staff", inactive_staff)

    if staff_members:
        staff_df = pd.DataFrame(staff_members)
        staff_df["Department"] = staff_df["department_id"].map(department_map)
        staff_df = staff_df.rename(
            columns={
                "id": "Staff ID",
                "full_name": "Full Name",
                "email": "Email",
                "department_id": "Department ID",
                "is_active": "Active"
            }
        )
        preferred_columns = [
            "Staff ID", "Full Name", "Email", "Department",
            "Department ID", "Active"
        ]
        staff_df = staff_df[
            [column for column in preferred_columns if column in staff_df.columns]
        ]
        st.dataframe(
            staff_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No staff members found.")

    if not department_names:
        st.warning(
            "There are no active departments. Activate or create a department "
            "before assigning staff to a department."
        )
        return

    st.divider()
    st.subheader("Add New Staff")

    with st.form("add_staff_form", clear_on_submit=True):
        new_full_name = st.text_input("Full Name")
        new_email = st.text_input("Email")
        new_password = st.text_input(
            "Password",
            type="password",
            help="Use a password with at least 8 characters."
        )
        new_department_name = st.selectbox(
            "Department",
            department_names,
            key="new_staff_department"
        )
        add_staff_button = st.form_submit_button(
            "Create Staff",
            use_container_width=True
        )

    if add_staff_button:
        if not new_full_name.strip():
            st.warning("Please enter the staff member's full name.")
        elif not new_email.strip():
            st.warning("Please enter the staff member's email.")
        elif len(new_password) < 8:
            st.warning("Password must contain at least 8 characters.")
        else:
            payload = {
                "full_name": new_full_name.strip(),
                "email": new_email.strip(),
                "password": new_password,
                "department_id": department_ids_by_name[new_department_name]
            }
            result = send_staff_request("POST", STAFF_URL, payload)
            if result:
                st.success("Staff member created successfully.")
                st.rerun()

    st.divider()
    st.subheader("Edit Staff Details")

    if staff_members:
        staff_options = {
            f'{member["id"]} - {member["full_name"]} ({member["email"]})': member
            for member in staff_members
        }
        selected_staff_label = st.selectbox(
            "Select staff member to edit",
            list(staff_options.keys()),
            key="edit_staff_selection"
        )
        selected_staff = staff_options[selected_staff_label]
        existing_department_id = selected_staff.get("department_id")

        # If the current department is inactive, default to the first active
        # department. The admin must explicitly save to reassign the staff member.
        if existing_department_id in department_ids_by_name.values():
            current_department_name = active_department_map[existing_department_id]
            default_department_index = department_names.index(current_department_name)
        else:
            default_department_index = 0
            st.warning(
                "This staff member belongs to an inactive department. "
                "Choose an active department before updating the staff record."
            )

        with st.form("edit_staff_form"):
            edit_full_name = st.text_input(
                "Full Name",
                value=selected_staff.get("full_name", "")
            )
            edit_email = st.text_input(
                "Email",
                value=selected_staff.get("email", "")
            )
            edit_department_name = st.selectbox(
                "Department",
                department_names,
                index=default_department_index,
                key="edit_staff_department"
            )
            update_staff_button = st.form_submit_button(
                "Update Staff",
                use_container_width=True
            )

        if update_staff_button:
            if not edit_full_name.strip():
                st.warning("Full name cannot be empty.")
            elif not edit_email.strip():
                st.warning("Email cannot be empty.")
            else:
                staff_id = selected_staff["id"]
                payload = {
                    "full_name": edit_full_name.strip(),
                    "email": edit_email.strip(),
                    "department_id": department_ids_by_name[edit_department_name]
                }
                result = send_staff_request(
                    "PUT",
                    f"{STAFF_URL}/{staff_id}",
                    payload
                )
                if result:
                    st.success("Staff details updated successfully.")
                    st.rerun()
    else:
        st.info("Add a staff member before using the edit option.")

    st.divider()
    st.subheader("Activate / Deactivate Staff")

    if staff_members:
        status_staff_options = {
            f'{member["id"]} - {member["full_name"]} ({member["email"]})': member
            for member in staff_members
        }
        status_staff_label = st.selectbox(
            "Select staff member",
            list(status_staff_options.keys()),
            key="status_staff_selection"
        )
        status_staff = status_staff_options[status_staff_label]
        current_status = status_staff.get("is_active", False)
        staff_id = status_staff["id"]

        if current_status:
            st.success("Current status: Active")
            if st.button(
                "Deactivate Selected Staff",
                key="deactivate_staff_button",
                use_container_width=True
            ):
                result = send_staff_request(
                    "PATCH",
                    f"{STAFF_URL}/{staff_id}/status",
                    {"is_active": False}
                )
                if result:
                    st.success("Staff member deactivated successfully.")
                    st.rerun()
        else:
            st.warning("Current status: Inactive")
            if st.button(
                "Activate Selected Staff",
                key="activate_staff_button",
                use_container_width=True
            ):
                result = send_staff_request(
                    "PATCH",
                    f"{STAFF_URL}/{staff_id}/status",
                    {"is_active": True}
                )
                if result:
                    st.success("Staff member activated successfully.")
                    st.rerun()
    else:
        st.info("No staff members are available for status management.")


# =====================================
# DISPLAY ALL COMPLAINTS
# =====================================

def display_complaints(data):
    st.header("City-wide Complaint Monitoring")

    if not data or not data.get("success"):
        st.warning("Unable to retrieve complaints.")
        return

    complaints = data.get("complaints", [])
    st.metric("Total Complaints Returned", data.get("total_returned", 0))

    if not complaints:
        st.info("No complaints available.")
        return

    complaint_df = pd.DataFrame(complaints)

    status_options = ["All"] + sorted(
        complaint_df["status"].dropna().unique().tolist()
    )
    selected_status = st.selectbox(
        "Filter complaints by status",
        status_options,
        key="complaint_status_filter"
    )

    if selected_status != "All":
        filtered_df = complaint_df[complaint_df["status"] == selected_status]
    else:
        filtered_df = complaint_df

    department_options = ["All"] + sorted(
        complaint_df["department"].dropna().unique().tolist()
    )
    selected_department = st.selectbox(
        "Filter complaints by department",
        department_options,
        key="complaint_department_filter"
    )

    if selected_department != "All":
        filtered_df = filtered_df[
            filtered_df["department"] == selected_department
        ]

    st.write(f"Showing {len(filtered_df)} complaints")
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )


# =====================================
# ADMIN LOGIN PAGE
# =====================================

if st.session_state.admin_token is None:
    st.subheader("Admin Login")

    with st.form("admin_login_form"):
        email = st.text_input("Admin Email")
        password = st.text_input("Admin Password", type="password")
        login_button = st.form_submit_button("Login")

    if login_button:
        if not email.strip() or not password:
            st.warning("Please enter your email and password.")
        else:
            result = login_admin(email, password)
            if result:
                st.session_state.admin_token = result["access_token"]
                st.session_state.admin_profile = result["admin"]
                st.success("Admin login successful!")
                st.rerun()
            else:
                st.error("Invalid admin email or password.")


# =====================================
# ADMIN DASHBOARD
# =====================================

else:
    profile = st.session_state.admin_profile

    if profile:
        st.success(f"Welcome, {profile['full_name']}")
        st.caption(f"Admin Email: {profile['email']}")

    col1, col2 = st.columns([5, 1])
    with col2:
        if st.button("Logout", use_container_width=True):
            st.session_state.admin_token = None
            st.session_state.admin_profile = None
            st.rerun()

    if st.button("Refresh Dashboard"):
        st.rerun()

    st.divider()

    # Load dashboard data
    stats = fetch_dashboard_stats()
    departments = fetch_departments()
    staff_data = fetch_staff()
    complaints_data = fetch_complaints()

    if stats:
        display_city_analytics(stats)

    st.divider()

    if departments:
        display_departments(departments)

    st.divider()

    if staff_data:
        display_staff(staff_data, departments)

    st.divider()

    if complaints_data:
        display_complaints(complaints_data)
