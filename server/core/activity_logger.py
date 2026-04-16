"""
Activity logger that integrates with WebSocket manager and database.
"""
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ActivityLogger:
    """
    Centralized activity logger that broadcasts to WebSocket clients
    and persists to database.
    """

    def __init__(self, connection_manager=None, db_session=None):
        """
        Initialize activity logger.

        Args:
            connection_manager: WebSocket connection manager instance
            db_session: Database session for persistence
        """
        self.connection_manager = connection_manager
        self.db_session = db_session

    async def log_activity(
        self,
        activity_type: str,
        title: str,
        details: str,
        status: str = "info",
        metadata: Optional[Dict[str, Any]] = None,
        persist: bool = True
    ):
        """
        Log an activity entry.

        Args:
            activity_type: Type of activity
            title: Short title
            details: Detailed description
            status: Status level ("info", "success", "warning", "error")
            metadata: Additional metadata
            persist: Whether to save to database
        """
        # Broadcast to WebSocket clients
        if self.connection_manager:
            await self.connection_manager.broadcast_activity(
                activity_type=activity_type,
                title=title,
                details=details,
                status=status,
                metadata=metadata
            )

        # Persist to database if enabled
        if persist and self.db_session:
            await self._persist_to_db(
                activity_type=activity_type,
                title=title,
                details=details,
                status=status,
                metadata=metadata
            )

        # Also log to application logger
        log_level = {
            "info": logging.INFO,
            "success": logging.INFO,
            "warning": logging.WARNING,
            "error": logging.ERROR
        }.get(status, logging.INFO)

        logger.log(log_level, f"[{activity_type}] {title}: {details}")

    async def log_tool_call(self, tool_name: str, parameters: Dict[str, Any]):
        """Log a tool call activity."""
        await self.log_activity(
            activity_type="tool_call",
            title=f"Calling tool: {tool_name}",
            details=f"Parameters: {parameters}",
            status="info",
            metadata={"tool": tool_name, "params": parameters}
        )

    async def log_tool_result(self, tool_name: str, result: Any, success: bool = True):
        """Log a tool result activity."""
        status = "success" if success else "error"
        await self.log_activity(
            activity_type="tool_result",
            title=f"Tool {tool_name} {'completed' if success else 'failed'}",
            details=str(result)[:500],  # Truncate long results
            status=status,
            metadata={"tool": tool_name, "success": success}
        )

    async def log_ai_thinking(self, message: str):
        """Log AI reasoning/thinking activity."""
        await self.log_activity(
            activity_type="ai_thinking",
            title="AI Reasoning",
            details=message,
            status="info"
        )

    async def log_api_call(self, api: str, endpoint: str, method: str):
        """Log an API call activity."""
        await self.log_activity(
            activity_type="api_call",
            title=f"{api} API Call",
            details=f"{method} {endpoint}",
            status="info",
            metadata={"api": api, "endpoint": endpoint, "method": method}
        )

    async def log_error(self, error_type: str, message: str, details: Optional[str] = None):
        """Log an error activity."""
        await self.log_activity(
            activity_type="error",
            title=f"Error: {error_type}",
            details=details or message,
            status="error",
            metadata={"error_type": error_type, "message": message}
        )

    async def _persist_to_db(
        self,
        activity_type: str,
        title: str,
        details: str,
        status: str,
        metadata: Optional[Dict[str, Any]]
    ):
        """
        Persist activity log to database.

        Args:
            activity_type: Type of activity
            title: Short title
            details: Detailed description
            status: Status level
            metadata: Additional metadata
        """
        try:
            # We need user_id to store an ActivityLog, but ActivityLogger
            # doesn't inherently have it unless we pass it.
            # Let's check if the db_session has been enriched with it by the caller
            user_id = getattr(self, 'current_user_id', None)

            if user_id and self.db_session:
                from db.models import ActivityLog
                import json

                log = ActivityLog(
                    user_id=user_id,
                    type=activity_type,
                    title=title,
                    details_json=json.dumps({"details": details, "metadata": metadata}),
                    status=status
                )
                self.db_session.add(log)
                self.db_session.commit()
        except Exception as e:
            logger.error(f"Failed to persist activity to database: {str(e)}")
