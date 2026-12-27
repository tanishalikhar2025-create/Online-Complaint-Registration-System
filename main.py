# Online Complaint Registration System
import json
import os
import hashlib
import requests

complaints = []

# Email and Password System
account_file = "account.json"

if not os.path.exists(account_file):

    print("\n===== CREATE ACCOUNT =====")

    email = input("Enter your Email: ")
    password = input("Create Password: ")

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    account = {
        "Email": email,
        "Password": password_hash
    }

    with open(account_file, "w") as f:
        json.dump(account, f)

    print("\nAccount Created Successfully!")

else:

    print("\n===== LOGIN =====")
    email = input("Enter your Email: ")
    password = input("Enter your Password: ")

    with open(account_file, "r") as f:
        account = json.load(f)

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    if email != account["Email"] or password_hash != account["Password"]:
        print("\nInvalid Email or Password!")
        exit()

    print("\nLogin Successfully!")


# Function to register complaint
def register_complaint():

    name = input("Enter your name: ")

    # Mobile Number Validation
    while True:
        mobile = input("Enter mobile number: ")

        if len(mobile) == 10 and mobile.isdigit():
            break

        else:
            print("Invalid Number!")
            print("Mobile number must be exactly 10 digits.")
    
# OTP Verification Function

def verify_mobile_otp(mobile):

    API_KEY = "YOUR_API_KEY"
    OTP_ID = "YOUR_OTP_ID"

    # Send OTP
    url = "https://www.fast2sms.com/dev/otp/send"

    headers = {
        "authorization": API_KEY,
        "Content-Type": "application/json"
    }

    data = {
        "mobile": mobile,
        "otp_id": OTP_ID,
        "otp_length": 6,
        "otp_expiry": 5
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=15
        )

        result = response.json()

        if response.status_code != 200 or not result.get("return"):
            print("OTP could not be sent!")
            return False

        print("\nOTP sent successfully to your mobile number!")

        # User enters OTP
        entered_otp = input("Enter OTP received on your mobile: ")

        # Verify OTP
        verify_url = "https://www.fast2sms.com/dev/otp/verify"

        verify_data = {
            "mobile": mobile,
            "otp": entered_otp
        }

        verify_response = requests.post(
            verify_url,
            headers=headers,
            json=verify_data,
            timeout=15
        )

        verify_result = verify_response.json()

        if verify_response.status_code == 200 and verify_result.get("return"):
            print("\nOTP Verified Successfully!")
            return True

        else:
            print("\nInvalid OTP!")
            return False

    except requests.RequestException:
        print("Network Error! Please try again.")
        return False
        # OTP Verification
    if not verify_mobile_otp(mobile):
        print("Mobile Verification Failed!")
        return

    # Complaint Category
    print("\nSelect Complaint Category:")
    print("1. Electricity")
    print("2. Mobile Recharge")
    print("3. Bank Balance")
    print("4. Internet")
    print("5. Other")

    categories = {
        "1": "Electricity",
        "2": "Mobile Recharge",
        "3": "Bank Balance",
        "4": "Internet",
        "5": "Other"
    }

    while True:
        category_choice = input("Enter your choice: ")

        if category_choice in categories:
            category = categories[category_choice]
            break

        else:
            print("Invalid Choice! Select again.")
    complaint = input("Enter your complaint: ")

    complaint_id = len(complaints) + 1

    data = {
        "ID": complaint_id,
        "Name": name,
        "Mobile": mobile,
        "Category": category,
        "Complaint": complaint,
        "Status": "Pending",
        "Rating":0,
        "Feedback":""
    }

    complaints.append(data)

    print("\nComplaint Registered Successfully!")
    print("Your Complaint ID is:", complaint_id)
    


# Function to view complaint
def view_complaint():
    cid = int(input("Enter Complaint ID: "))

    for c in complaints:
        if c["ID"] == cid:
            print("\nComplaint Details")
            print("Name:", c["Name"])
            print("Mobile:", c["Mobile"])
            print("Category:", c["Category"])
            print("Complaint:", c["Complaint"])
            print("Status:", c["Status"])
            return

    print("Complaint Not Found!")


# Function to view all complaints
def view_all():
    if len(complaints) == 0:
        print("No Complaints Available")
    else:
        for c in complaints:
            print("\nID:", c["ID"])
            print("Name:", c["Name"])
            print("Mobile:", c["Mobile"])
            print("Category:", c["Category"])

            print("Complaint:", c["Complaint"])

            print("Status:", c["Status"])


# Function to update complaint status
def update_status():
    cid = int(input("Enter Complaint ID: "))

    for c in complaints:
        if c["ID"] == cid:
            c["Status"] = input("Enter New Status: ")
            print("Status Updated Successfully!")
            return

    print("Complaint Not Found!")
# Function to give Feedback and Rating
def give_feedback():

    cid = int(input("Enter Complaint ID: "))

    for c in complaints:

        if c["ID"] == cid:

            if c["Status"].lower() != "resolved":
                print("Feedback can be given only after complaint is resolved!")
                return

            if c["Rating"] != 0:
                print("Feedback Already Submitted!")
                return

            print("\n===== FEEDBACK & RATING =====")
            print("1. ⭐")
            print("2. ⭐⭐")
            print("3. ⭐⭐⭐")
            print("4. ⭐⭐⭐⭐")
            print("5. ⭐⭐⭐⭐⭐")

            while True:

                rating = input("Give Rating (1-5): ")

                if rating.isdigit() and 1 <= int(rating) <= 5:
                    c["Rating"] = int(rating)
                    break

                else:
                    print("Invalid Rating! Enter between 1 and 5.")

            feedback = input("Share your experience: ")

            c["Feedback"] = feedback

            print("\nThank You for Your Feedback!")
            print("Your Rating:", "⭐" * c["Rating"])
            print("Your Feedback:", c["Feedback"])

            return

    print("Complaint Not Found!")


# Main Menu
while True:
    print("\n===== ONLINE COMPLAINT SYSTEM =====")
    print("1. Register Complaint")
    print("2. View Complaint")
    print("3. View All Complaints (Admin)")
    print("4. Update Complaint Status (Admin)")
    print("5. Exit")
    print("6. Give Feedback & Rating")
    choice = input("Enter Your Choice: ")

    if choice == "1":
        register_complaint()

    elif choice == "2":
        view_complaint()

    elif choice == "3":
        view_all()

    elif choice == "4":
        update_status()

    elif choice == "5":
        print("Thank You!")
        break
    
    elif choice == "6":
        give_feedback()


    else:
        print("Invalid Choice! Try Again.")