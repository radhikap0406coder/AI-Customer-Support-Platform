
from src.rag_pipeline import generate_answer

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Depends
from src.sentiment_analysis import analyze_sentiment
from typing import Literal
from pydantic import BaseModel, EmailStr, Field
from pymongo import MongoClient
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from bson import ObjectId
import joblib
import os
import jwt

from dotenv import load_dotenv
from pwdlib import PasswordHash
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pathlib import Path


# Load environment variables
load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")
SECRET_KEY = os.getenv("SECRET_KEY")

if not ADMIN_USERNAME or not ADMIN_PASSWORD_HASH or not SECRET_KEY:
    raise ValueError("Admin authentication settings missing in .env")


password_hash = PasswordHash.recommended()
security = HTTPBearer(auto_error=False)


app = FastAPI(
    title="Resora AI - Customer Support System",
    version="1.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Load ML models
department_model = joblib.load(
    "models/ticket_classifier_svm.pkl"
)

priority_model = joblib.load(
    "models/priority_classifier_svm.pkl"
)


# Connect to MongoDB
client = MongoClient(
    "mongodb://127.0.0.1:27017",
    serverSelectionTimeoutMS=3000
)

client.admin.command("ping")

db = client["customer_support_db"]
tickets_collection = db["tickets"]
customers_collection = db["customers"]


# =========================
# REQUEST MODELS
# =========================

class TicketRequest(BaseModel):
    message: str


class StatusUpdate(BaseModel):
    status: Literal["Open", "In Progress", "Resolved", "Closed"]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class QuestionRequest(BaseModel):
    question: str
    history: list[ChatMessage] = Field(default_factory=list)


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class CustomerRegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class CustomerLoginRequest(BaseModel):
    email: EmailStr
    password: str


# =========================
# AUTHENTICATION
# =========================

def create_access_token(subject: str, role: str = "admin"):

    payload = {
        "sub": subject,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm="HS256"
    )


def verify_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in to access the admin dashboard."
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=["HS256"]
        )

        if (
            payload.get("sub") != ADMIN_USERNAME
            or payload.get("role") != "admin"
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid admin authentication."
            )

        return payload["sub"]

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired login session."
        )


def verify_customer(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in to access your account."
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=["HS256"]
        )

        if payload.get("role") != "customer":
            raise HTTPException(
                status_code=403,
                detail="Customer access only."
            )

        customer_id = payload.get("sub")

        customer = customers_collection.find_one({
            "_id": ObjectId(customer_id)
        })

        if customer is None:
            raise HTTPException(
                status_code=401,
                detail="Customer account not found."
            )

        return customer

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired login session."
        )


def get_optional_customer(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    if credentials is None:
        return None

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=["HS256"]
        )

        if payload.get("role") != "customer":
            raise HTTPException(
                status_code=403,
                detail="Invalid customer access."
            )

        customer = customers_collection.find_one({
            "_id": ObjectId(payload["sub"])
        })

        if customer is None:
            raise HTTPException(
                status_code=401,
                detail="Customer account not found."
            )

        return customer

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired login session."
        )


# =========================
# CUSTOMER TICKETS
# =========================

@app.get("/customer/my-tickets")
def get_my_tickets(
    customer: dict = Depends(verify_customer)
):

    tickets = list(
        tickets_collection.find(
            {"customer_id": str(customer["_id"])},
            {"_id": 0}
        ).sort("created_at", -1)
    )

    for ticket in tickets:
        ticket["created_at"] = ticket["created_at"].isoformat()

    return tickets


# =========================
# ADMIN LOGIN
# =========================

@app.post("/admin/login")
def admin_login(request: AdminLoginRequest):

    if request.username != ADMIN_USERNAME:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    if not password_hash.verify(
        request.password,
        ADMIN_PASSWORD_HASH
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    access_token = create_access_token(request.username, "admin")

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "message": "Admin login successful!"
    }


# =========================
# CUSTOMER REGISTRATION
# =========================

@app.post("/customer/register")
def register_customer(request: CustomerRegisterRequest):

    existing_customer = customers_collection.find_one({
        "email": request.email.lower()
    })

    if existing_customer:
        raise HTTPException(
            status_code=400,
            detail="Email is already registered."
        )

    hashed_password = password_hash.hash(request.password)

    customer = {
        "name": request.name.strip(),
        "email": request.email.lower(),
        "password": hashed_password
    }

    customers_collection.insert_one(customer)

    return {
        "message": "Registration successful!",
        "email": request.email.lower()
    }


# =========================
# CUSTOMER LOGIN
# =========================

@app.post("/customer/login")
def customer_login(request: CustomerLoginRequest):

    customer = customers_collection.find_one({
        "email": request.email.lower()
    })

    if not customer:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    if not password_hash.verify(
        request.password,
        customer["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    access_token = create_access_token(
        str(customer["_id"]),
        "customer"
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "message": "Customer login successful!",
        "customer": {
            "name": customer["name"],
            "email": customer["email"]
        }
    }


# =========================
# HOME
# =========================

@app.get("/")
def home():

    return {
        "message": "Resora AI Customer Support API is running!"
    }


# =========================
# SUPPORT MESSAGE VALIDATION
# =========================

def is_valid_support_message(message: str):

    message = message.lower().strip()

    if len(message.split()) < 2:
        return False

    support_keywords = [
        "order", "delivery", "refund", "payment",
        "money", "return", "cancel", "product",
        "account", "login", "password", "email",
        "website", "app", "error", "issue",
        "problem", "broken", "damaged", "received",
        "charged", "bill", "invoice", "support",
        "help", "service", "technical", "internet",
        "network", "subscription", "customer",
        "transaction", "access", "unable", "request"
    ]

    words = message.split()

    return any(
        keyword in words
        for keyword in support_keywords
    )


# =========================
# CREATE SUPPORT TICKET
# =========================

@app.post("/predict")
def predict_ticket(
    ticket: TicketRequest,
    customer: dict | None = Depends(get_optional_customer)
):

    message = ticket.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    if not is_valid_support_message(message):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid customer support query."
        )

    department = department_model.predict([message])[0]
    priority = priority_model.predict([message])[0]

    sentiment_result = analyze_sentiment(message)

    sentiment = sentiment_result["sentiment"]
    sentiment_score = sentiment_result["sentiment_score"]

    ticket_data = {
        "ticket_id": str(uuid4()),
        "message": message,
        "department": department,
        "priority": priority,
        "sentiment": sentiment,
        "sentiment_score": sentiment_score,
        "status": "Open",
        "customer_id": str(customer["_id"]) if customer else None,
        "created_at": datetime.now(timezone.utc)
    }

    tickets_collection.insert_one(ticket_data)

    return {
        "ticket_id": ticket_data["ticket_id"],
        "customer_message": message,
        "predicted_department": department,
        "predicted_priority": priority,
        "predicted_sentiment": sentiment,
        "sentiment_score": sentiment_score,
        "status": "Open",
        "message": "Ticket created successfully!"
    }


# =========================
# GET ALL TICKETS
# =========================

@app.get("/tickets")
def get_tickets(admin: str = Depends(verify_admin)):

    tickets = list(
        tickets_collection.find({}, {"_id": 0})
    )

    for ticket in tickets:
        ticket["created_at"] = ticket["created_at"].isoformat()

    return tickets


# =========================
# UPDATE TICKET STATUS
# =========================

@app.put("/tickets/{ticket_id}/status")
def update_ticket_status(
    ticket_id: str,
    update: StatusUpdate,
    admin: str = Depends(verify_admin)
):

    result = tickets_collection.update_one(
        {"ticket_id": ticket_id},
        {"$set": {"status": update.status}}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
        "ticket_id": ticket_id,
        "new_status": update.status,
        "message": "Ticket status updated successfully!"
    }


# =========================
# GET TICKET BY ID
# =========================

@app.get("/tickets/{ticket_id}")
def get_ticket_by_id(ticket_id: str):

    ticket = tickets_collection.find_one(
        {"ticket_id": ticket_id},
        {"_id": 0}
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    ticket["created_at"] = ticket["created_at"].isoformat()

    return ticket


# =========================
# RESORA AI - RAG CHATBOT
# =========================

@app.post("/ask")
def ask_resora(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    history = [
        message.model_dump()
        for message in request.history
    ]

    try:
        result = generate_answer(question, history)

        return {
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:
        print("Resora AI Error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Resora AI is temporarily unavailable. Please try again."
        )
