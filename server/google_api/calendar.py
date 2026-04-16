from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import datetime

async def create_event(creds, summary, location, description, start_time, end_time):
    """
    Creates an event in Google Calendar.

    Args:
        creds: Google OAuth credentials object.
        summary: Title of the event.
        location: Location of the event.
        description: Description of the event.
        start_time: Start time in ISO format (e.g., '2023-10-27T09:00:00-07:00').
        end_time: End time in ISO format (e.g., '2023-10-27T17:00:00-07:00').

    Returns:
        The created event object or None if an error occurred.
    """
    try:
        service = build('calendar', 'v3', credentials=creds)
        event = {
            'summary': summary,
            'location': location,
            'description': description,
            'start': {
                'dateTime': start_time,
                'timeZone': 'America/Los_Angeles', # Consider making this configurable
            },
            'end': {
                'dateTime': end_time,
                'timeZone': 'America/Los_Angeles', # Consider making this configurable
            },
        }
        event = service.events().insert(calendarId='primary', body=event).execute()
        return event
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None

async def list_upcoming_events(creds, max_results=10):
    """
    Lists upcoming events in Google Calendar.

    Args:
        creds: Google OAuth credentials object.
        max_results: Maximum number of events to retrieve (default is 10).

    Returns:
        A list of event dictionaries or None if an error occurred.
    """
    try:
        service = build('calendar', 'v3', credentials=creds)
        now = datetime.datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time
        events_result = service.events().list(calendarId='primary', timeMin=now,
                                              maxResults=max_results, singleEvents=True,
                                              orderBy='startTime').execute()
        events = events_result.get('items', [])
        return events
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None
