"""
AI Orchestrator - Connects chat interface with Google Workspace tools
Handles AI model calls, tool execution, and response formatting
"""

import json
import logging
import datetime
import asyncio
from typing import Any, Dict, List, Optional, Tuple
from openai import AsyncOpenAI
from sqlalchemy.orm import Session

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

from db.models import Settings, GoogleToken, User
from .activity_logger import ActivityLogger

logger = logging.getLogger(__name__)


class AIOrchestrator:
    """Orchestrates AI model calls and tool execution"""

    def __init__(self, db_session: Session, user_id: int, activity_logger: Optional[ActivityLogger] = None):
        self.db_session = db_session
        self.user_id = user_id
        self.client: Optional[AsyncOpenAI] = None
        self.model_name: Optional[str] = None
        self.activity_logger = activity_logger

    async def initialize(self):
        """Load AI settings from database and initialize client"""
        # Fetch settings from database for this user
        settings = self.db_session.query(Settings).filter(Settings.user_id == self.user_id).first()

        if not settings:
            # Fallback to defaults if no settings found
            api_url = "http://localhost:11434/v1"
            self.model_name = "llama3"
            api_key = "ollama"
        else:
            api_url = settings.ai_api_url or "http://localhost:11434/v1"
            self.model_name = settings.ai_model or "llama3"
            api_key = settings.get_ai_api_key() or "ollama"

        self.client = AsyncOpenAI(
            base_url=api_url,
            api_key=api_key
        )

        logger.info(f"AI Orchestrator initialized for user {self.user_id} with model: {self.model_name}")

    def get_google_credentials(self) -> Optional[Credentials]:
        """Fetch and refresh Google OAuth credentials for the user"""
        token_record = self.db_session.query(GoogleToken).filter(GoogleToken.user_id == self.user_id).first()

        if not token_record:
            logger.error(f"No Google token found for user {self.user_id}")
            return None

        creds = Credentials(
            token=token_record.get_access_token(),
            refresh_token=token_record.get_refresh_token(),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=None,  # Will be loaded if needed for refresh
            client_secret=None,
            scopes=json.loads(token_record.scopes) if token_record.scopes else []
        )

        # Refresh token if expired
        if creds.expired and creds.refresh_token:
            logger.info(f"Refreshing Google token for user {self.user_id}")

            # Load client ID and secret from settings
            settings = self.db_session.query(Settings).filter(Settings.user_id == self.user_id).first()

            if settings:
                creds.client_id = settings.google_client_id
                creds.client_secret = settings.get_google_client_secret()

            creds.refresh(Request())

            # Update token in database
            token_record.set_access_token(creds.token)
            if creds.expiry:
                token_record.expires_at = creds.expiry
            self.db_session.commit()

        return creds

    def get_system_prompt(self) -> str:
        """Construct system prompt with available Google tools"""
        return """You are a helpful AI assistant that can control Google Workspace (Gmail, Drive, Calendar).

You have access to the following tools:

1. gmail_send - Send an email via Gmail
2. gmail_read - Read emails from Gmail inbox
3. drive_upload - Upload a file to Google Drive
4. drive_search - Search for files in Google Drive
5. calendar_create - Create a calendar event

Rules:
- When a user asks you to perform an action, use the appropriate tool.
- Always confirm destructive or major actions before executing them.
- Respond naturally and helpfully.
- When using tools, explain what you're doing.
- If a tool fails, inform the user and try to explain why if possible.
"""

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Define JSON schemas for available Google tools"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "gmail_send",
                    "description": "Send an email via Gmail",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "to": {
                                "type": "string",
                                "description": "Recipient email address"
                            },
                            "subject": {
                                "type": "string",
                                "description": "Email subject"
                            },
                            "body": {
                                "type": "string",
                                "description": "Email body content"
                            }
                        },
                        "required": ["to", "subject", "body"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "gmail_read",
                    "description": "Read recent emails from Gmail inbox",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "max_results": {
                                "type": "integer",
                                "description": "Maximum number of emails to retrieve",
                                "default": 10
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "drive_upload",
                    "description": "Upload a file to Google Drive",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_name": {
                                "type": "string",
                                "description": "Name of the file"
                            },
                            "content": {
                                "type": "string",
                                "description": "File content (text)"
                            },
                            "mime_type": {
                                "type": "string",
                                "description": "MIME type of the file",
                                "default": "text/plain"
                            }
                        },
                        "required": ["file_name", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "drive_search",
                    "description": "Search for files in Google Drive",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "calendar_create",
                    "description": "Create a calendar event",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "summary": {
                                "type": "string",
                                "description": "Event title"
                            },
                            "start_time": {
                                "type": "string",
                                "description": "Start time (ISO 8601 format)"
                            },
                            "end_time": {
                                "type": "string",
                                "description": "End time (ISO 8601 format)"
                            },
                            "location": {
                                "type": "string",
                                "description": "Location of the event (optional)"
                            },
                            "description": {
                                "type": "string",
                                "description": "Event description (optional)"
                            }
                        },
                        "required": ["summary", "start_time", "end_time"]
                    }
                }
            }
        ]

    async def call_ai_model(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Call AI model API with messages and optional tools"""
        if not self.client:
            raise RuntimeError("AI Orchestrator not initialized")

        try:
            kwargs = {
                "model": self.model_name,
                "messages": messages,
            }

            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"

            response = await self.client.chat.completions.create(**kwargs)

            return {
                "content": response.choices[0].message.content,
                "tool_calls": response.choices[0].message.tool_calls,
                "finish_reason": response.choices[0].finish_reason
            }

        except Exception as e:
            logger.error(f"Error calling AI model: {e}")
            if self.activity_logger:
                await self.activity_logger.log_error("AI_API_ERROR", str(e))
            raise

    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Tuple[bool, Any]:
        """Execute a tool call and return (success, result)"""
        if self.activity_logger:
            await self.activity_logger.log_tool_call(tool_name, arguments)

        try:
            creds = self.get_google_credentials()
            if not creds:
                return False, "Google account not connected or credentials expired."

            # Import Google API wrappers
            from google_api import gmail, drive, calendar

            if tool_name == "gmail_send":
                # Wrapper takes: (creds, sender, to, subject, message_text)
                # We'll use 'me' as sender
                result = await gmail.send_email(
                    creds, "me", arguments["to"], arguments["subject"], arguments["body"]
                )
                success = result is not None
                if self.activity_logger:
                    await self.activity_logger.log_tool_result(tool_name, result, success)
                return success, result

            elif tool_name == "gmail_read":
                # Wrapper takes: (creds, max_results)
                result = await gmail.read_recent_emails(
                    creds, max_results=arguments.get("max_results", 10)
                )
                success = result is not None
                if self.activity_logger:
                    await self.activity_logger.log_tool_result(tool_name, f"Retrieved {len(result) if result else 0} emails", success)
                return success, result

            elif tool_name == "drive_upload":
                # Wrapper takes: (creds, file_path, file_name, mime_type)
                # Since we get 'content' from AI, we'll need a temporary file or modify wrapper
                import tempfile
                import os

                with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
                    tmp.write(arguments["content"])
                    tmp_path = tmp.name

                try:
                    result = await drive.upload_file(
                        creds, tmp_path, arguments["file_name"], arguments.get("mime_type", "text/plain")
                    )
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)

                success = result is not None
                if self.activity_logger:
                    await self.activity_logger.log_tool_result(tool_name, result, success)
                return success, result

            elif tool_name == "drive_search":
                # Wrapper takes: (creds, query)
                result = await drive.search_files(creds, query=arguments["query"])
                success = result is not None
                if self.activity_logger:
                    await self.activity_logger.log_tool_result(tool_name, f"Found {len(result) if result else 0} files", success)
                return success, result

            elif tool_name == "calendar_create":
                # Wrapper takes: (creds, summary, location, description, start_time, end_time)
                result = await calendar.create_event(
                    creds,
                    arguments["summary"],
                    arguments.get("location", ""),
                    arguments.get("description", ""),
                    arguments["start_time"],
                    arguments["end_time"]
                )
                success = result is not None
                if self.activity_logger:
                    await self.activity_logger.log_tool_result(tool_name, result, success)
                return success, result

            else:
                return False, f"Unknown tool: {tool_name}"

        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            if self.activity_logger:
                await self.activity_logger.log_error("TOOL_EXECUTION_ERROR", str(e), f"Tool: {tool_name}")
            return False, str(e)

    async def process_message(
        self,
        user_message: str,
        chat_history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Main orchestration method:
        1. Construct messages with system prompt
        2. Call AI model
        3. Execute any tool calls
        4. Return formatted response
        """
        # Build messages list
        messages = [
            {"role": "system", "content": self.get_system_prompt()}
        ]
        messages.extend(chat_history)
        messages.append({"role": "user", "content": user_message})

        # Get tool definitions
        tools = self.get_tool_definitions()

        # Call AI model
        ai_response = await self.call_ai_model(messages, tools)

        # Check if AI wants to use tools
        tool_results = []
        if ai_response["tool_calls"]:
            # Inform UI that AI is thinking/using tools
            if self.activity_logger:
                await self.activity_logger.log_ai_thinking("AI decided to use tools to fulfill the request.")

            for tool_call in ai_response["tool_calls"]:
                tool_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)

                logger.info(f"Executing tool: {tool_name} with args: {arguments}")

                success, result = await self.execute_tool(tool_name, arguments)

                tool_results.append({
                    "tool": tool_name,
                    "arguments": arguments,
                    "success": success,
                    "result": result
                })

                # Add tool interaction to messages
                messages.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [tool_call]
                })
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result) if success else str(result)
                })

            # Get final response from AI after tool execution
            final_ai_response = await self.call_ai_model(messages)
            ai_response["content"] = final_ai_response["content"]

        return {
            "message": ai_response["content"],
            "tool_calls": tool_results
        }
