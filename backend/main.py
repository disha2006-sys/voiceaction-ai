from pydantic import BaseModel
import os

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from database import get_db
from models import User, Workflow
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    role_required
)

from rag_service import ask_policy
from voice_service import convert_voice_to_text


app = FastAPI(
    title="VoiceAction AI",
    description="Voice-powered workflow management system",
    version="1.0.0"
)


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str = "staff"
    manager_invite_code: str | None = None


class PolicyQuestion(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "VoiceAction AI API is running!"}


# REGISTER
@app.post("/register")
def register(user: RegisterRequest, db: Session = Depends(get_db)):

    role = user.role.strip().lower()

    if role not in ["staff", "manager"]:
        raise HTTPException(
            status_code=400,
            detail="Role must be staff or manager"
        )

    if role == "manager":
        invite_code = os.getenv("MANAGER_INVITE_CODE")

        if not invite_code:
            raise HTTPException(
                status_code=503,
                detail="Manager registration is currently unavailable"
            )

        if user.manager_invite_code != invite_code:
            raise HTTPException(
                status_code=403,
                detail="Invalid manager invite code"
            )

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        name=user.name,
        email=str(user.email),
        password=hash_password(user.password),
        role=role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.id,
        "role": new_user.role
    }


# LOGIN
@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        form_data.password,
        existing_user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token({
        "sub": str(existing_user.id),
        "role": existing_user.role
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# PROTECTED PROFILE
@app.get("/profile")
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }


# GET ALL TEAM MEMBERS (MANAGER ONLY)
@app.get("/users")
def get_users(
    current_user: User = Depends(role_required("manager")),
    db: Session = Depends(get_db)
):
    users = db.query(User).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
        for user in users
    ]


# MANAGER ACCESS
@app.get("/manager-test")
def manager_test(
    current_user: User = Depends(role_required("manager"))
):
    return {"message": "Manager access granted"}


# CREATE WORKFLOW
@app.post("/workflows")
def create_workflow(
    title: str,
    description: str,
    assigned_to: int,
    current_user: User = Depends(role_required("manager")),
    db: Session = Depends(get_db)
):
    staff = db.query(User).filter(
        User.id == assigned_to,
        User.role == "staff"
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    new_workflow = Workflow(
        title=title,
        description=description,
        assigned_to=assigned_to
    )

    db.add(new_workflow)
    db.commit()
    db.refresh(new_workflow)

    return {
        "message": "Workflow created successfully",
        "workflow_id": new_workflow.id
    }


# GET WORKFLOWS
@app.get("/workflows")
def get_workflows(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role == "manager":
        workflows = db.query(Workflow).all()
    else:
        workflows = db.query(Workflow).filter(
            Workflow.assigned_to == current_user.id
        ).all()

    return workflows


# COMPLETE WORKFLOW
@app.put("/workflows/{workflow_id}/complete")
def complete_workflow(
    workflow_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    workflow = db.query(Workflow).filter(
        Workflow.id == workflow_id
    ).first()

    if not workflow:
        raise HTTPException(
            status_code=404,
            detail="Workflow not found"
        )

    if (
        current_user.role != "manager"
        and workflow.assigned_to != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="Permission denied"
        )

    workflow.status = "completed"

    db.commit()
    db.refresh(workflow)

    return {
        "message": "Workflow completed successfully",
        "workflow_id": workflow.id,
        "status": workflow.status
    }


# POLICY AI
@app.post("/api/policy/ask")
def policy_ask(data: PolicyQuestion):
    answer = ask_policy(data.question)

    return {
        "question": data.question,
        "answer": answer
    }


@app.get("/api/policy/status")
def policy_status():
    return {
        "message": "Company Policy AI is Ready!"
    }


# VOICE POLICY AI - BROWSER AUDIO UPLOAD
@app.post("/api/policy/voice")
async def voice_policy(
    audio: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    if audio.content_type not in [
        "audio/wav",
        "audio/x-wav",
        "audio/wave"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Please upload a WAV audio recording"
        )

    audio_bytes = await audio.read()

    if not audio_bytes:
        raise HTTPException(
            status_code=400,
            detail="Audio recording is empty"
        )

    if len(audio_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Audio file is too large. Maximum size is 10 MB"
        )

    question = convert_voice_to_text(audio_bytes)

    if question in [
        "Could not understand audio",
        "Speech service unavailable"
    ] or question.startswith("Audio processing failed"):
        raise HTTPException(
            status_code=400,
            detail=question
        )

    answer = ask_policy(question)

    return {
        "voice_question": question,
        "answer": answer
    }
