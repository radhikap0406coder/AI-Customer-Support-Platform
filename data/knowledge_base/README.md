# Resora AI – Intelligent Customer Support Platform

Resora AI is an AI-powered customer support platform that helps businesses manage customer complaints and support requests efficiently. It combines Machine Learning, sentiment analysis, and Retrieval-Augmented Generation (RAG) to classify support tickets, understand customer queries, and provide policy-based responses.

The platform also provides separate customer and admin interfaces for ticket submission, tracking, and management.

## Key Features

### 1. Machine Learning-Based Ticket Classification
- Automatically predicts the appropriate support department.
- Classifies ticket priority.
- Uses a trained Support Vector Machine (SVM) model.

### 2. Sentiment Analysis
- Analyzes customer messages to identify sentiment.
- Categorizes messages as Positive, Negative, or Neutral.
- Uses VADER sentiment analysis.

### 3. AI-Powered RAG Chatbot
- Answers customer questions using company policy documents.
- Uses Retrieval-Augmented Generation (RAG).
- Integrates Google's Gemini API.
- Supports conversational context through chat history.

### 4. Customer Portal
- Customer registration and login.
- Submit support tickets.
- Track submitted tickets.
- View ticket status and history.

### 5. Admin Dashboard
- Secure admin authentication.
- View and manage customer support tickets.
- Filter tickets by department, priority, and status.
- Update ticket status.
- View ticket statistics and sentiment analytics.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Machine Learning | Scikit-learn, SVM |
| Sentiment Analysis | VADER |
| Generative AI | Google Gemini API |
| RAG | LangChain, FAISS |
| Database | MongoDB |
| Authentication | JWT |

## How It Works

1. A customer submits a support request.
2. The ML model predicts the support department and ticket priority.
3. Sentiment analysis evaluates the customer's message.
4. The ticket is stored in MongoDB.
5. The customer can track the ticket through the customer dashboard.
6. The admin reviews the ticket and updates its status.
7. Customers can use the RAG chatbot to get answers based on available support policies.

## Project Structure

```text
AI-Customer-Support-Platform/
│
├── frontend/
│   ├── index.html
│   ├── admin.html
│   ├── customer-dashboard.html
│   ├── script.js
│   ├── admin.js
│   ├── customer-dashboard.js
│   └── style.css
│
├── models/
│   ├── ticket_classifier_svm.pkl
│   └── priority_classifier_svm.pkl
│
├── src/
│   ├── rag_pipeline.py
│   ├── retrieve_knowledge.py
│   └── sentiment_analysis.py
│
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Note: Update this structure if your actual project contains additional files or folders.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Resora-AI.git
cd Resora-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and configure the required environment variables.

Add your own:
- Google Gemini API key.
- MongoDB connection string.
- Admin authentication credentials.
- JWT secret key.

Never upload your actual `.env` file or API keys to GitHub.

### 5. Start the Backend

```bash
uvicorn main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the Frontend

Open the `frontend` folder in VS Code and run `index.html` using the Live Server extension.

Make sure the backend is running before using the application.

## Future Improvements

- Deploy the complete platform to a cloud hosting service.
- Add more advanced ticket analytics.
- Improve ML classification performance with additional training data.
- Add email notifications for ticket status updates.
-Add ai agents for automation 

## Author

**Radhika Patel**

B.Tech – Computer Science and Engineering (AI/ML)

GitHub: https://github.com/radhikap0406coder

LinkedIn: https://linkedin.com/in/radhikaa-patel/

---

*Resora AI – Making Customer Support Smarter with AI.*