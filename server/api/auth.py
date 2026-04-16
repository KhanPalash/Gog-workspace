from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime
import json
import os
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build

from db.database import get_db
from db.models import User, GoogleToken

router = APIRouter()

# Scopes needed for the application
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/drive.readonly',
    'https://www.googleapis.com/auth/drive.metadata.readonly',
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/calendar.events'
]

# Client secrets file from the root directory
CLIENT_SECRETS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
    "client_secret.json"
)

def get_oauth_flow(redirect_uri="http://localhost:8000/api/auth/google/callback"):
    """Initialize the OAuth flow using the client secrets file."""
    if not os.path.exists(CLIENT_SECRETS_FILE):
        raise HTTPException(
            status_code=500, 
            detail=f"client_secret.json not found at {CLIENT_SECRETS_FILE}"
        )
        
    flow = google_auth_oauthlib.flow.Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES
    )
    flow.redirect_uri = redirect_uri
    return flow

@router.get("/google/url")
async def get_google_auth_url(request: Request):
    """Generate the Google OAuth 2.0 consent URL."""
    try:
        # Check if client secret file exists first to give a clear error
        if not os.path.exists(CLIENT_SECRETS_FILE):
            raise HTTPException(
                status_code=500, 
                detail="client_secret.json file is missing. Please download it from Google Cloud Console and place it in the project root."
            )
            
        flow = get_oauth_flow()
        
        # Generate URL with offline access to get refresh token
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'  # Force consent to ensure we get a refresh token
        )
        
        return {"auth_url": authorization_url, "state": state}
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/google/callback")
async def google_auth_callback(
    request: Request,
    code: str = Query(...),
    state: str = Query(None),
    db: Session = Depends(get_db)
):
    """Handle the OAuth callback from Google and store tokens."""
    try:
        flow = get_oauth_flow()
        
        # Exchange authorization code for tokens
        flow.fetch_token(code=code)
        credentials = flow.credentials
        
        # Use the Google API to get user info
        service = build('oauth2', 'v2', credentials=credentials)
        user_info = service.userinfo().get().execute()
        
        email = user_info.get('email')
        google_id = user_info.get('id')
        
        if not email or not google_id:
            raise HTTPException(status_code=400, detail="Could not retrieve user info from Google")
            
        # Check if user exists, or create new
        user = db.query(User).filter(User.google_id == google_id).first()
        if not user:
            user = User(email=email, google_id=google_id)
            db.add(user)
            db.commit()
            db.refresh(user)
            
        # Update or create token record
        token_record = db.query(GoogleToken).filter(GoogleToken.user_id == user.id).first()
        
        if not token_record:
            token_record = GoogleToken(
                user_id=user.id,
                expires_at=datetime.utcnow()  # Will be updated below
            )
            db.add(token_record)
            
        # Store tokens (they will be encrypted by the model setter methods)
        token_record.set_access_token(credentials.token)
        if credentials.refresh_token:
            token_record.set_refresh_token(credentials.refresh_token)
            
        # Convert expiry to datetime if needed
        if hasattr(credentials, 'expiry') and credentials.expiry:
            token_record.expires_at = credentials.expiry
        else:
            # Fallback if expiry not available (unlikely with Google)
            token_record.expires_at = datetime.utcnow()
            
        token_record.scopes = json.dumps(SCOPES)
        db.commit()
        
        # Redirect to frontend dashboard or return success
        # Depending on your frontend architecture, this might redirect to localhost:3000
        # For now, return a success response that a browser can display
        
        html_content = """
        <html>
            <head>
                <title>Authentication Successful</title>
                <style>
                    body { font-family: Arial, sans-serif; text-align: center; margin-top: 50px; }
                    .success { color: green; font-size: 24px; font-weight: bold; }
                    .message { margin-top: 20px; font-size: 16px; }
                </style>
                <script>
                    // Notify parent window if opened in popup
                    if (window.opener) {
                        window.opener.postMessage('google_auth_success', '*');
                        setTimeout(() => window.close(), 1500);
                    }
                </script>
            </head>
            <body>
                <div class="success">✓ Authentication Successful</div>
                <div class="message">Your Google account has been connected. You can now close this window.</div>
            </body>
        </html>
        """
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Authentication failed: {str(e)}")

@router.get("/status")
async def get_auth_status(db: Session = Depends(get_db)):
    """Check if the user has valid Google OAuth tokens."""
    # In a real app with sessions/JWT, we'd get the current user ID from the request
    # For this local AI controller, we assume a single user model or get the first user
    user = db.query(User).first()
    
    if not user:
        return {
            "authenticated": False, 
            "status": "no_user",
            "message": "No user registered"
        }
        
    token_record = db.query(GoogleToken).filter(GoogleToken.user_id == user.id).first()
    
    if not token_record:
        return {
            "authenticated": False, 
            "status": "no_token",
            "message": "User exists but has no Google tokens"
        }
        
    # Check if we have a refresh token (if not, and access token is expired, we're in trouble)
    has_refresh = token_record.refresh_token_encrypted is not None
    
    # We could also verify the token is still valid with Google, 
    # but for simple status check, having the tokens in DB is enough
    
    return {
        "authenticated": True,
        "status": "valid",
        "email": user.email,
        "expires_at": token_record.expires_at.isoformat() if token_record.expires_at else None,
        "has_refresh_token": has_refresh
    }
