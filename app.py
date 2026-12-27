import streamlit as st
from database import get_connection
from account import signup, login

# Page Configuration
st.set_page_config(
    page_title="Online Complaint System",
    page_icon="📋",
    layout="wide"
)

# Session State
if "user" not in st.session_state:
    st.session_state.user = None

# Website Heading
st.title("📋 Online Complaint Registration System")
st.caption("Register and track your complaints easily.")

# ---------------------------------
# LOGIN AND SIGNUP
# ---------------------------------

if st.session_state.user is None:

    tab1, tab2 = st.tabs(["Login", "Create Account"])

    with tab1:
        st.subheader("Login")

        email = st.text_input("Enter Email", key="login_email")
        password = st.text_input(
            "Enter Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            user = login(email, password)

            if user:
                st.session_state.user = user
                st.success("Login Successfully!")
                st.rerun()

            else:
                st.error("Invalid Email or Password!")

    with tab2:
        st.subheader("Create Account")

        name = st.text_input("Enter Name", key="signup_name")
        new_email = st.text_input("Enter Email", key="signup_email")
        new_password = st.text_input(
            "Create Password",
            type="password",
            key="signup_password"
        )

        if st.button("Create Account", use_container_width=True):

            if name and new_email and new_password:

                if signup(name, new_email, new_password):
                    st.success("Account Created Successfully!")
                    st.info("Now login with your account.")

                else:
                    st.error("Email already exists or account creation failed.")

            else:
                st.warning("Please fill all fields.")

# ---------------------------------
# MAIN MENU
# ---------------------------------

else:

    user = st.session_state.user

    st.sidebar.title("Main Menu")
    st.sidebar.write("Welcome,", user["name"])

    if user["role"] == "Admin":

        menu = st.sidebar.radio(
            "Select Option",
            [
                "Register Complaint",
                "View Complaint",
                "View All Complaints",
                "Update Complaint Status",
                "Feedback & Rating"
            ]
        )

    else:

        menu = st.sidebar.radio(
            "Select Option",
            [
                "Register Complaint",
                "View Complaint",
                "Feedback & Rating"
            ]
        )

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()

    # ---------------------------------
    # 1. REGISTER COMPLAINT
    # ---------------------------------

    if menu == "Register Complaint":

        st.header("📝 Register Complaint")

        with st.form("complaint_form"):

            name = st.text_input("Enter Your Name")

            mobile = st.text_input(
                "Enter Mobile Number",
                max_chars=10
            )

            category = st.selectbox(
                "Select Complaint Category",
                [
                    "Electricity",
                    "Mobile Recharge",
                    "Bank Balance",
                    "Internet",
                    "Other"
                ]
            )

            complaint = st.text_area("Enter Your Complaint")

            submit = st.form_submit_button("Submit Complaint")

            if submit:

                if not name or not complaint:
                    st.warning("Please fill all fields.")

                elif len(mobile) != 10 or not mobile.isdigit():
                    st.error("Mobile number must be exactly 10 digits.")

                else:

                    conn = get_connection()
                    cursor = conn.cursor()

                    query = """
                    INSERT INTO complaints
                    (user_id, name, mobile, category, complaint)
                    VALUES (%s, %s, %s, %s, %s)
                    """

                    cursor.execute(
                        query,
                        (
                            user["user_id"],
                            name,
                            mobile,
                            category,
                            complaint
                        )
                    )

                    conn.commit()

                    id = cursor.lastrowid

                    cursor.close()
                    conn.close()

                    st.success("Complaint Registered Successfully!")
                    st.info(f"Your Complaint ID is: {id}")

    # ---------------------------------
    # 2. VIEW COMPLAINT
    # ---------------------------------

    elif menu == "View Complaint":

        st.header("🔍 View Complaint")

        cid = st.number_input(
            "Enter Complaint ID",
            min_value=1,
            step=1
        )

        if st.button("Search Complaint"):

            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            if user["role"] == "Admin":
                cursor.execute(
                    "SELECT * FROM complaints WHERE id=%s",
                    (cid,)
                )
            else:
                cursor.execute(
                    """SELECT * FROM complaints
                    WHERE id=%s AND user_id=%s""",
                    (cid, user["user_id"])
                )

            result = cursor.fetchone()

            cursor.close()
            conn.close()

            if result:

                st.subheader("Complaint Details")

                st.write("Name:", result["name"])
                st.write("Mobile:", result["mobile"])
                st.write("Category:", result["category"])
                st.write("Complaint:", result["complaint"])
                st.write("Status:", result["status"])

            else:
                st.error("Complaint Not Found!")

    # ---------------------------------
    # 3. VIEW ALL COMPLAINTS (ADMIN)
    # ---------------------------------

    elif menu == "View All Complaints":

        st.header("📋 All Complaints")

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM complaints ORDER BY id DESC")

        records = cursor.fetchall()

        cursor.close()
        conn.close()

        if records:
            st.dataframe(records, use_container_width=True)
        else:
            st.info("No Complaints Available.")

    # ---------------------------------
    # 4. UPDATE COMPLAINT STATUS (ADMIN)
    # ---------------------------------

    elif menu == "Update Complaint Status":

        st.header("✏️ Update Complaint Status")

        cid = st.number_input(
            "Enter Complaint ID",
            min_value=1,
            step=1
        )

        new_status = st.selectbox(
            "Select New Status",
            ["Pending", "In Progress", "Resolved"]
        )

        if st.button("Update Status"):

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE complaints
                SET status=%s
                WHERE id=%s
                """,
                (new_status, cid)
            )

            conn.commit()

            if cursor.rowcount > 0:
                st.success("Status Updated Successfully!")
            else:
                st.error("Complaint Not Found!")

            cursor.close()
            conn.close()

    # ---------------------------------
    # 5. FEEDBACK AND RATING
    # ---------------------------------

    elif menu == "Feedback & Rating":

        st.header("⭐ Feedback & Rating")

        cid = st.number_input(
            "Enter Complaint ID",
            min_value=1,
            step=1
        )

        rating = st.select_slider(
            "Give Rating",
            options=[1, 2, 3, 4, 5],
            value=5
        )

        feedback = st.text_area("Share Your Experience")

        if st.button("Submit Feedback"):

            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute
            (   """
                UPDATE complaints
                SET rating=%s, feedback=%s
                WHERE id=%s
                """,
                (rating, feedback, cid)
            )

            result = cursor.fetchone()

            if not result:
                st.error("Complaint Not Found!")

            elif result["status"].lower() != "resolved":
                st.warning(
                    "Feedback can be given only after complaint is resolved!"
                )

            elif result["rating"] != 0:
                st.warning("Feedback Already Submitted!")

            else:

                cursor.execute(
                    """
                    UPDATE complaints
                    SET rating=%s, feedback=%s
                    WHERE id=%s
                    """,
                    (rating, feedback, cid)
                )

                conn.commit()

                st.success("Thank You for Your Feedback!")
                st.write("Your Rating:", "⭐" * rating)
                st.write("Your Feedback:", feedback)

            cursor.close()
            conn.close()