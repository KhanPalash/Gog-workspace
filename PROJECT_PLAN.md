# Google Workspace AI Controller - Project Plan

## Overview
A fully local, open-source application that provides a conversational AI interface to fully control a user's Google Workspace. It features a split-pane UI (Chat & Activity Log) and allows users to configure any OpenAI-compatible AI model as the "brain". Everything runs locally to ensure maximum privacy and easy setup for end-users.

## Architecture (Local-First 2-Tier System)
1. **Frontend (Web UI)**: Next.js (React), Tailwind CSS
2. **Backend & AI Proxy**: Python (FastAPI)
3. **Database**: Local SQLite (for sessions, logs, configurations)

## Directory Structure
```
/google-workspace
│
├── /client          # Frontend (Next.js)
│   ├── /src
│   │   ├── /components  # Chatbox, ActivityLog, Settings
│   │   ├── /app         # Next.js App Router (Pages)
│   │   └── /lib         # API clients
│   └── package.json
│
├── /server          # Backend (Python/FastAPI)
│   ├── /api          # FastAPI routers
│   ├── /core         # AI logic, Tool mapping, Configs
│   ├── /google_api   # Google Workspace API wrappers
│   ├── /db           # SQLite database models and setup
│   ├── main.py       # FastAPI application entry point
│   └── requirements.txt
│
└── PROJECT_PLAN.md  # This file
```

## Core Features & Components

### 1. Fully Local Execution & Storage
*   No cloud database required. Users just clone the repo and run.
*   **SQLite Database:** Stores chat history, detailed activity logs (tool calls, API responses), and application settings locally.

### 2. Authentication & Credentials (Local Storage)
*   **Dual-Mode Setup:**
    *   **Manual:** Input Google OAuth Client ID & Secret in the Settings UI.
    *   **Web Login:** Standard Google OAuth consent flow. Opens browser, asks for all necessary Google Workspace scopes (Gmail, Drive, Calendar, etc.), and securely saves the Access/Refresh tokens locally in the SQLite DB.

### 3. Web UI (Frontend)
*   **Homepage (`/`) - Split View:**
    *   **Left Pane (Chatbox):** User inputs commands. Displays AI responses.
    *   **Right Pane (Activity Log):** Real-time visualization of AI reasoning, tool calls, and API responses pulled from the local backend via WebSockets or polling.
*   **Settings Page (`/settings`):**
    *   **AI Configuration:** Fields for API Base URL, Model Name, and API Key (supports standard OpenAI API format, Ollama, etc.).
    *   **Google Credentials:** Input fields for Client ID/Secret and the "Login with Google" button.

### 4. Backend & AI Proxy (Python)
*   **FastAPI:** Handles routing and WebSocket connections for real-time logs.
*   **AI Orchestrator:**
    *   Constructs system prompts defining available Google tools.
    *   Parses AI tool-call requests, executes local Python functions wrapping Google APIs, and returns results.
*   **Google Workspace Wrappers:** Uses `google-api-python-client` to execute actions based on local tokens.

## Implementation Steps

### Phase 1: Foundation & Local Database
1.  Initialize Next.js (`client`) and Python FastAPI (`server`) projects.
2.  Set up the local SQLite database in Python (using SQLAlchemy or similar) for storing configs and logs.

### Phase 2: Authentication & Settings
3.  Build the Settings UI (Frontend) to input AI configs and Google Client ID/Secret.
4.  Implement the local OAuth flow (Backend): generate auth URL, handle redirect, exchange code for tokens, and save to SQLite.

### Phase 3: Google APIs & AI Tools Mapping
5.  Develop Python wrappers for core Google APIs (Gmail, Drive, Calendar).
6.  Define JSON schemas for the AI tools corresponding to these wrappers.

### Phase 4: Chat & Real-time Logs
7.  Implement the Chat API endpoint linking the AI model and Google tools.
8.  Implement WebSockets in FastAPI to stream execution logs to the Frontend.
9.  Build the Chatbox and Activity Log UI components.

### Phase 5: Open Source Prep
10. Write setup scripts (e.g., `setup.sh` or `docker-compose.yml`) so users can start both frontend and backend with a single command.
11. Add detailed README.
