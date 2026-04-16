"""
Chat API endpoint - Handles user messages and AI responses
"""

import logging
import json
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc

from core.ai_orchestrator import AIOrchestrator
from core.activity_logger import ActivityLogger
from db.database import get_db
from db.models import ChatMessage, ActivityLog, User

logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    user_id: int  # Added user_id to identify which user is making the request


class ChatResponse(BaseModel):
    message: str
    tool_calls: List[dict] = []


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Main chat endpoint:
    1. Receive user message
    2. Load chat history
    3. Call AI orchestrator
    4. Execute tools if needed
    5. Store message and activity logs
    6. Broadcast activity via WebSocket
    7. Return response
    """
    try:
        # Avoid circular imports by putting it inside the method or finding another way.
        # But actually we can just import connection_manager from where it's globally stored if possible.
        # Alternatively, we can let the caller handle websocket or import it locally:
        from main import connection_manager

        # Check if user exists
        user = db.query(User).filter(User.id == request.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Load chat history for this user
        history_records = (
            db.query(ChatMessage)
            .filter(ChatMessage.user_id == request.user_id)
            .order_by(ChatMessage.timestamp.asc())
            .limit(20)
            .all()
        )

        chat_history = [
            {"role": msg.role, "content": msg.content}
            for msg in history_records
        ]

        # Initialize activity logger
        activity_logger = ActivityLogger(connection_manager=connection_manager, db_session=db)
        # Store user_id on logger for persistence
        activity_logger.current_user_id = request.user_id

        # Store user message
        user_msg = ChatMessage(
            user_id=request.user_id,
            role="user",
            content=request.message
        )
        db.add(user_msg)
        db.commit()

        # Log activity: User message received
        await activity_logger.log_activity(
            activity_type="user_message",
            title="User Message",
            details=f"Received message from user {request.user_id}",
            metadata={"message": request.message},
            persist=False  # We handle ChatMessages separately
        )

        # Initialize and call AI orchestrator
        orchestrator = AIOrchestrator(db, request.user_id, activity_logger)
        await orchestrator.initialize()

        # Process message through AI
        response = await orchestrator.process_message(request.message, chat_history)

        # Store assistant message
        assistant_msg = ChatMessage(
            user_id=request.user_id,
            role="assistant",
            content=response["message"]
        )
        db.add(assistant_msg)

        # Log AI response activity
        await activity_logger.log_activity(
            activity_type="ai_response",
            title="AI Response",
            details=response["message"][:100] + "..." if len(response["message"]) > 100 else response["message"],
            status="success",
            persist=False
        )

        db.commit()

        # Broadcast final chat message
        await connection_manager.broadcast({
            "type": "chat_complete",
            "message": response["message"],
            "tool_calls": response.get("tool_calls", [])
        })

        return ChatResponse(
            message=response["message"],
            tool_calls=response.get("tool_calls", [])
        )

    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{user_id}")
async def get_chat_history(
    user_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Retrieve chat history for a user"""
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == user_id)
        .order_by(desc(ChatMessage.timestamp))
        .limit(limit)
        .all()
    )

    return {
        "user_id": user_id,
        "messages": [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in reversed(messages)
        ]
    }


@router.get("/activity/{user_id}")
async def get_activity_log(
    user_id: int,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Retrieve activity log for a user"""
    logs = (
        db.query(ActivityLog)
        .filter(ActivityLog.user_id == user_id)
        .order_by(desc(ActivityLog.timestamp))
        .limit(limit)
        .all()
    )

    return {
        "user_id": user_id,
        "activities": [
            {
                "type": log.type,
                "title": log.title,
                "details": json.loads(log.details_json) if log.details_json else None,
                "status": log.status,
                "timestamp": log.timestamp.isoformat()
            }
            for log in reversed(logs)
        ]
    }
