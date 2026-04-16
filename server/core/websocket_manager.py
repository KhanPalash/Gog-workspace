"""
WebSocket connection manager for handling multiple clients and broadcasting activity logs.
"""
from fastapi import WebSocket
from typing import Dict, List, Any
from datetime import datetime
import json
import asyncio
import logging
import uuid

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections and broadcasts activity logs."""

    def __init__(self):
        # Store active connections with client IDs
        self.active_connections: Dict[str, WebSocket] = {}
        # Heartbeat task references
        self.heartbeat_tasks: Dict[str, asyncio.Task] = {}
        # Heartbeat interval in seconds
        self.heartbeat_interval = 30

    async def connect(self, websocket: WebSocket) -> str:
        """
        Accept a new WebSocket connection and start heartbeat.

        Args:
            websocket: The WebSocket connection

        Returns:
            client_id: Unique identifier for this connection
        """
        await websocket.accept()
        client_id = str(uuid.uuid4())[:8]
        self.active_connections[client_id] = websocket

        # Start heartbeat for this connection
        task = asyncio.create_task(self._heartbeat(client_id, websocket))
        self.heartbeat_tasks[client_id] = task

        logger.info(f"Client {client_id} connected. Total connections: {len(self.active_connections)}")
        return client_id

    def disconnect(self, websocket: WebSocket):
        """
        Remove a WebSocket connection and cancel its heartbeat.

        Args:
            websocket: The WebSocket connection to remove
        """
        # Find and remove the connection
        client_id = None
        for cid, ws in self.active_connections.items():
            if ws == websocket:
                client_id = cid
                break

        if client_id:
            # Cancel heartbeat task
            if client_id in self.heartbeat_tasks:
                self.heartbeat_tasks[client_id].cancel()
                del self.heartbeat_tasks[client_id]

            # Remove connection
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        """
        Send a message to a specific client.

        Args:
            message: Dictionary containing message data
            websocket: Target WebSocket connection
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {str(e)}")
            self.disconnect(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        """
        Broadcast a message to all connected clients.

        Args:
            message: Dictionary containing message data
        """
        disconnected = []

        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client {client_id}: {str(e)}")
                disconnected.append(websocket)

        # Clean up disconnected clients
        for websocket in disconnected:
            self.disconnect(websocket)

    async def broadcast_activity(
        self,
        activity_type: str,
        title: str,
        details: str,
        status: str = "info",
        metadata: Dict[str, Any] = None
    ):
        """
        Broadcast an activity log entry to all connected clients.

        Args:
            activity_type: Type of activity (e.g., "tool_call", "ai_response", "error")
            title: Short title for the activity
            details: Detailed description
            status: Status level ("info", "success", "warning", "error")
            metadata: Additional metadata to include
        """
        message = {
            "type": activity_type,
            "timestamp": self.get_timestamp(),
            "title": title,
            "details": details,
            "status": status
        }

        if metadata:
            message["metadata"] = metadata

        await self.broadcast(message)
        logger.debug(f"Broadcasted activity: {activity_type} - {title}")

    async def _heartbeat(self, client_id: str, websocket: WebSocket):
        """
        Send periodic ping messages to keep connection alive.

        Args:
            client_id: Client identifier
            websocket: WebSocket connection
        """
        try:
            while True:
                await asyncio.sleep(self.heartbeat_interval)

                # Check if connection still exists
                if client_id not in self.active_connections:
                    break

                try:
                    await websocket.send_json({
                        "type": "ping",
                        "timestamp": self.get_timestamp()
                    })
                except Exception as e:
                    logger.warning(f"Heartbeat failed for client {client_id}: {str(e)}")
                    self.disconnect(websocket)
                    break

        except asyncio.CancelledError:
            logger.debug(f"Heartbeat cancelled for client {client_id}")

    def get_connection_count(self) -> int:
        """Get the number of active connections."""
        return len(self.active_connections)

    @staticmethod
    def get_timestamp() -> str:
        """Get current timestamp in ISO format."""
        return datetime.utcnow().isoformat() + "Z"
