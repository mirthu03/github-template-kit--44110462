# 📧 AI-Powered Email Invoice Extractor

An AI-powered application that automatically extracts important invoice information from email messages using **Groq AI, Python, and Streamlit**. The application identifies customer details, company names, billing descriptions, invoice amounts, and payment statuses, then stores the extracted information in a structured Markdown log file.

https://aiinvoiceextractor462.streamlit.app/

## 🚀 Project Overview

Managing invoice information manually from multiple emails can be time-consuming and error-prone.

This project simplifies the process using Generative AI. It analyzes email content, extracts relevant invoice details, and displays the results through an interactive Streamlit web application.

## 🎯 Objectives

- Automate invoice information extraction from emails.
- Identify customer and company details.
- Extract invoice numbers and billing descriptions.
- Identify invoice amounts and payment statuses.
- Store extracted information in a Markdown log file.
- Provide a simple and interactive user interface.

## ✨ Features

- **AI-Powered Extraction:** Uses Groq AI to understand email content.
- **Sample Email Selection:** Includes five fictional invoice emails for testing.
- **Custom Email Input:** Allows users to paste their own invoice email content.
- **Structured Output:** Displays extracted information in an organized format.
- **Invoice Logging:** Saves extracted records into `log.md`.
- **Interactive Interface:** Built using Streamlit.
- **Secure API Configuration:** Uses environment variables and Streamlit Secrets.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Groq AI | AI-based information extraction |
| Streamlit | Web application interface |
| Groq Python SDK | API integration |
| Python-dotenv | Environment variable management |
| Markdown | Invoice record storage |
| VS Code | Development environment |
| GitHub | Version control and project hosting |
| Streamlit Community Cloud | Application deployment |

## 📂 Project Structure

```text
AI_Invoice_Extractor/
│
├── extract.py
├── log.md
├── requirements.txt
├── .env
├── .gitignore
├── README.md
└── .venv/
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd AI_Invoice_Extractor
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Groq API Key

Create a `.env` file in the project directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from:

https://console.groq.com/

**Security:** Never upload your `.env` file or expose your API key publicly.

### 5. Run the Application

```bash
streamlit run extract.py
```

Open the local application:

```text
http://localhost:8501
```

## 🔄 Application Workflow

1. Select one of the five sample invoice emails or enter custom email content.
2. Preview the selected email.
3. Click the Extract Invoice Details button.
4. Groq AI analyzes the email content.
5. The application extracts the required invoice information.
6. Review the extracted results.
7. Click Save Invoice to store the record in `log.md`.

## 📊 Information Extracted

| Field | Description |
|---|---|
| Customer Name | Name of the customer |
| Company Name | Customer's company |
| Invoice Number | Unique invoice identifier |
| Billing Description | Description of billed services or products |
| Invoice Amount | Total invoice amount |
| Payment Status | Paid, Pending, or Unpaid |

## 📄 Sample Output

```text
Customer Name: John Smith
Company Name: ABC Technologies
Invoice Number: INV1001
Billing: Website Development
Amount: Rs. 25,000
Payment: Paid
```

## 📁 Invoice Log

Extracted invoice information is stored in `log.md` using Markdown formatting.

The log maintains structured records containing customer names, company names, invoice numbers, billing details, amounts, and payment statuses.

## 🌐 Deployment

The application can be deployed using Streamlit Community Cloud.

Deployment steps:

1. Push the project repository to GitHub.
2. Visit https://share.streamlit.io/
3. Connect your GitHub repository.
4. Select `extract.py` as the main application file.
5. Add the `GROQ_API_KEY` in the Streamlit Secrets settings.
6. Deploy the application.

## 🔐 Security Considerations

- API keys are stored using environment variables.
- `.env` is excluded from GitHub using `.gitignore`.
- Streamlit Cloud Secrets are used for deployment configuration.
- Invoice information should be handled carefully when processing real customer data.

## 🔮 Future Enhancements

- Direct Gmail integration for automatic invoice retrieval.
- PDF invoice upload and text extraction.
- Multiple invoice processing.
- Duplicate invoice detection.
- Database integration for permanent storage.
- Invoice analytics and payment summaries.
- Download extracted records as CSV or Excel.

## 🎓 Learning Outcomes

Through this project, I explored:

- Python application development.
- Generative AI integration using Groq.
- Prompt engineering for structured data extraction.
- API integration and environment variable management.
- Streamlit application development.
- Markdown-based data logging.
- GitHub version control and cloud deployment.

## 👩‍💻 Author

**G. Miruthula**

Computer Science and Engineering Student

## 📜 License

This project is developed for educational and learning purposes.
