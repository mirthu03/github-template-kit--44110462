
import os
import json
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Invoice Extractor",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI-Powered Invoice Extractor")
st.write(
    "Extract important invoice information from emails "
    "using Groq AI."
)

# --------------------------------------------------
# GROQ API KEY CONFIGURATION
# --------------------------------------------------

# Load API key from local .env file
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

# If not available locally, check Streamlit Cloud Secrets
if not API_KEY:
    try:
        API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        API_KEY = None

# Stop application if API key is missing
if not API_KEY:
    st.error(
        "Groq API key not found. "
        "Please configure your .env file or Streamlit Cloud Secrets."
    )
    st.stop()

# Initialize Groq client
client = Groq(api_key=API_KEY)

# --------------------------------------------------
# SAMPLE INVOICE EMAILS
# --------------------------------------------------

sample_emails = {
    "Invoice 1 - ABC Technologies": """
    Subject: Invoice Payment Confirmation

    Dear John Smith,

    Please find your invoice details below.

    Company: ABC Technologies
    Invoice Number: INV1001
    Description: Website Development
    Invoice Amount: Rs. 25,000
    Payment Status: Paid

    Thank you for your business.
    """,

    "Invoice 2 - Bright Future Pvt Ltd": """
    Subject: Pending Invoice Notification

    Dear Priya Sharma,

    Your invoice details are provided below.

    Company: Bright Future Pvt Ltd
    Invoice Number: INV1002
    Description: Annual Software Subscription
    Invoice Amount: Rs. 12,500
    Payment Status: Pending

    Kindly complete the payment at the earliest.
    """,

    "Invoice 3 - RK Enterprises": """
    Subject: Invoice Details

    Dear Rahul Kumar,

    Thank you for choosing our services.

    Company: RK Enterprises
    Invoice Number: INV1003
    Description: Digital Marketing Services
    Invoice Amount: Rs. 18,000
    Payment Status: Paid

    Thank you.
    """,

    "Invoice 4 - NextGen Systems": """
    Subject: Payment Reminder

    Dear Sneha Reddy,

    Please check your invoice information.

    Company: NextGen Systems
    Invoice Number: INV1004
    Description: Laptop and Accessories
    Invoice Amount: Rs. 65,000
    Payment Status: Unpaid

    Please complete your payment.
    """,

    "Invoice 5 - LearnPro Academy": """
    Subject: Training Invoice

    Dear Arjun Kumar,

    Here are your training invoice details.

    Company: LearnPro Academy
    Invoice Number: INV1005
    Description: Python Training Program
    Invoice Amount: Rs. 8,500
    Payment Status: Paid

    Thank you for enrolling with us.
    """
}

# --------------------------------------------------
# FUNCTION: EXTRACT INVOICE DETAILS USING GROQ
# --------------------------------------------------

def extract_invoice(email_text):

    prompt = f"""
    You are an intelligent invoice information extraction assistant.

    Read the following email and extract these details:

    1. customer_name
    2. company_name
    3. invoice_number
    4. billing_description
    5. invoice_amount
    6. payment_status

    Return ONLY a valid JSON object.

    If any information is missing, use "Not Found".

    Email:
    {email_text}

    Required JSON format:
    {{
        "customer_name": "",
        "company_name": "",
        "invoice_number": "",
        "billing_description": "",
        "invoice_amount": "",
        "payment_status": ""
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    result = response.choices[0].message.content

    # Convert AI response into a Python dictionary
    result = result.strip()

    # Handle responses wrapped in Markdown code fences
    if result.startswith("```"):
        result = result.replace("```json", "")
        result = result.replace("```", "").strip()

    return json.loads(result)


# --------------------------------------------------
# FUNCTION: SAVE DETAILS TO LOG.MD
# --------------------------------------------------

def save_to_log(data):

    file_exists = os.path.exists("log.md")

    with open("log.md", "a", encoding="utf-8") as file:

        if not file_exists or os.path.getsize("log.md") == 0:
            file.write("# Extracted Invoice Records\n\n")

        file.write("\n---\n")
        file.write("## Invoice Record\n\n")
        file.write(
            f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        )

        for key, value in data.items():
            formatted_key = key.replace("_", " ").title()
            file.write(f"**{formatted_key}:** {value}\n\n")


# --------------------------------------------------
# USER INPUT SECTION
# --------------------------------------------------

st.subheader("📩 Select an Email")

input_option = st.radio(
    "Choose your email input method:",
    ["Select Sample Invoice", "Enter Custom Email"],
    horizontal=True
)

email_text = ""

if input_option == "Select Sample Invoice":

    selected_email = st.selectbox(
        "Choose an invoice email:",
        list(sample_emails.keys())
    )

    email_text = sample_emails[selected_email]

    st.text_area(
        "Selected Email Content",
        value=email_text,
        height=220,
        disabled=True
    )

else:

    email_text = st.text_area(
        "Paste your invoice email here:",
        height=220,
        placeholder="Enter the complete invoice email..."
    )

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "invoice_data" not in st.session_state:
    st.session_state.invoice_data = None

if "invoice_saved" not in st.session_state:
    st.session_state.invoice_saved = False

# --------------------------------------------------
# EXTRACT BUTTON
# --------------------------------------------------

if st.button("🔍 Extract Invoice Details", type="primary"):

    if not email_text.strip():

        st.warning("Please select or enter an email first.")

    else:

        with st.spinner("AI is extracting invoice details..."):

            try:
                extracted_data = extract_invoice(email_text)

                st.session_state.invoice_data = extracted_data
                st.session_state.invoice_saved = False

                st.success("Invoice details extracted successfully!")

            except json.JSONDecodeError:
                st.error(
                    "AI returned an invalid response. "
                    "Please try again."
                )

            except Exception as error:
                st.error(f"Extraction failed: {error}")

# --------------------------------------------------
# DISPLAY EXTRACTED INFORMATION
# --------------------------------------------------

if st.session_state.invoice_data:

    st.divider()

    st.subheader("📋 Extracted Invoice Information")

    data = st.session_state.invoice_data

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Customer Name**")
        st.info(data.get("customer_name", "Not Found"))

        st.write("**Company Name**")
        st.info(data.get("company_name", "Not Found"))

        st.write("**Invoice Number**")
        st.info(data.get("invoice_number", "Not Found"))

    with col2:
        st.write("**Billing Description**")
        st.info(data.get("billing_description", "Not Found"))

        st.write("**Invoice Amount**")
        st.info(data.get("invoice_amount", "Not Found"))

        st.write("**Payment Status**")
        st.info(data.get("payment_status", "Not Found"))

    # --------------------------------------------------
    # SAVE BUTTON
    # --------------------------------------------------

    st.divider()

    if not st.session_state.invoice_saved:

        if st.button("💾 Save Invoice to log.md"):

            try:
                save_to_log(data)

                st.session_state.invoice_saved = True

                st.success("Invoice details saved successfully!")

            except Exception as error:
                st.error(f"Unable to save invoice: {error}")

    else:
        st.success("This invoice has already been saved in this session.")

# --------------------------------------------------
# INVOICE HISTORY
# --------------------------------------------------

st.divider()

st.subheader("📚 Invoice History")

if os.path.exists("log.md"):

    with open("log.md", "r", encoding="utf-8") as file:
        log_content = file.read()

    if log_content.strip():
        st.markdown(log_content)
    else:
        st.info("No invoice records available yet.")

else:
    st.info("No invoice records saved yet.")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption("AI-Powered Invoice Extractor | Built using Python, Streamlit and Groq AI")
st.caption("Developed by G. Miruthula")
