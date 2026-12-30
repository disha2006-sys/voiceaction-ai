
# VoiceAction AI 🎙️

An AI-powered workflow management system that combines voice interaction, secure authentication, and Retrieval-Augmented Generation (RAG) to simplify company workflow and policy management.

## 🚀 Features

- Secure user registration and login using JWT.
- Role-Based Access Control (Manager and Staff).
- Workflow creation, assignment and completion.
- AI-powered Company Policy Assistant.
- RAG-based PDF document question answering.
- Voice-based AI policy interaction.
- Interactive Streamlit dashboard.

## 🛠️ Technology Stack

- Python
- FastAPI
- Streamlit
- Neon PostgreSQL
- SQLAlchemy
- JWT Authentication
- Google Gemini AI
- LangChain
- ChromaDB
- SpeechRecognition

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Dashboard]
    B --> C[FastAPI Backend]
    C --> D[JWT Authentication]
    C --> E[Role Based Access Control]
    C --> F[Workflow Management]
    F --> G[(Neon PostgreSQL)]
    C --> H[AI Policy Assistant]
    H --> I[RAG Service]
    I --> J[Company Policy PDF]
    I --> K[ChromaDB]
    H --> L[Google Gemini]
    B --> M[Voice Assistant]
    M --> C
```

## 📁 Project Structure

```text
voiceaction-ai/
├── backend/
│   ├── main.py
│   ├── dashboard.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── ai_service.py
│   ├── rag_service.py
│   ├── voice_service.py
│   ├── company_policy.pdf
│   └── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone Repository

```bash
git clone https://github.com/disha2006-sys/voiceaction-ai.git
cd voiceaction-ai
```

### 2. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 3. Environment Variables

Create a `.env` file inside the backend folder.

```env
DATABASE_URL=your_database_url
SECRET_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Never publish your actual API keys or `.env` file.

### 4. Run Backend

```bash
cd backend
python -m uvicorn main:app --reload
```

Swagger API documentation: `http://127.0.0.1:8000/docs`

### 5. Run Frontend

Open another terminal:

```bash
cd backend
streamlit run dashboard.py
```

Dashboard: `http://localhost:8501`

## 🔐 Security

- Password hashing
- JWT authentication
- Protected API endpoints
- Role-based authorization
- Workflow access control

## 👩‍💻 Developer

**Disha Sathavara**

GitHub: https://github.com/disha2006-sys

## 📌 Project Status

Core implementation completed. Cloud deployment and final live verification are in progress.
