import base64
from email.message import EmailMessage
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

async def send_email(creds, sender, to, subject, message_text):
    """
    Sends an email using the Gmail API.

    Args:
        creds: Google OAuth credentials object.
        sender: Email address of the sender.
        to: Email address of the recipient.
        subject: Subject of the email.
        message_text: Body of the email.

    Returns:
        The sent message object or None if an error occurred.
    """
    try:
        service = build('gmail', 'v1', credentials=creds)
        message = EmailMessage()
        message.set_content(message_text)
        message['To'] = to
        message['From'] = sender
        message['Subject'] = subject

        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {'raw': encoded_message}

        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        return send_message
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None

async def read_recent_emails(creds, max_results=10):
    """
    Reads recent emails using the Gmail API.

    Args:
        creds: Google OAuth credentials object.
        max_results: Maximum number of emails to retrieve (default is 10).

    Returns:
        A list of email message dictionaries or None if an error occurred.
    """
    try:
        service = build('gmail', 'v1', credentials=creds)
        results = service.users().messages().list(userId='me', maxResults=max_results).execute()
        messages = results.get('messages', [])
        
        email_data = []
        for msg in messages:
            msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
            email_data.append(msg_data)
        
        return email_data
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None
