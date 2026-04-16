"""
FastAPI application entry point with WebSocket support for real-time activity logs.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from core.websocket_manager import ConnectionManager
from api import chat, settings, auth
from db.database import init_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize WebSocket connection manager
connection_manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Initializing database...")
    init_db()  # synchronous function
    logger.info("Application startup complete")
    yield
    # Shutdown
    logger.info("Application shutdown")


# Create FastAPI app
app = FastAPI(
    title="Google Workspace AI Controller",
    description="Local AI-powered Google Workspace automation",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(settings.router, prefix="/api/settings", tags=["settings"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "Google Workspace AI Controller API"}


@app.websocket("/ws/activity")
async def websocket_activity_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time activity log streaming.

    Clients connect here to receive real-time updates about:
    - AI reasoning steps
    - Tool calls and executions
    - API responses
    - Errors and warnings
    """
    client_id = await connection_manager.connect(websocket)
    logger.info(f"Client {client_id} connected to activity stream")

    try:
        # Send welcome message
        await connection_manager.send_personal_message(
            {
                "type": "connection",
                "timestamp": connection_manager.get_timestamp(),
                "title": "Connected to Activity Stream",
                "details": f"Client ID: {client_id}",
                "status": "success"
            },
            websocket
        )

        # Keep connection alive and handle incoming messages
        while True:
            # Receive messages from client (for ping/pong or commands)
            data = await websocket.receive_text()

            if data == "ping":
                await connection_manager.send_personal_message(
                    {
                        "type": "pong",
                        "timestamp": connection_manager.get_timestamp()
                    },
                    websocket
                )

    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
        logger.info(f"Client {client_id} disconnected from activity stream")
    except Exception as e:
        logger.error(f"WebSocket error for client {client_id}: {str(e)}")
        connection_manager.disconnect(websocket)


@app.get("/api/health")
async def health_check():
    """Health check with WebSocket connection info."""
    return {
        "status": "healthy",
        "websocket_connections": connection_manager.get_connection_count(),
        "active_clients": list(connection_manager.active_connections.keys())
    }


# Make connection_manager available to other modules
app.state.connection_manager = connection_manager
