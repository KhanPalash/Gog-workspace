from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

async def list_files(creds, max_results=10):
    """
    Lists files in Google Drive.

    Args:
        creds: Google OAuth credentials object.
        max_results: Maximum number of files to retrieve (default is 10).

    Returns:
        A list of file dictionaries or None if an error occurred.
    """
    try:
        service = build('drive', 'v3', credentials=creds)
        results = service.files().list(
            pageSize=max_results, fields="nextPageToken, files(id, name)").execute()
        items = results.get('files', [])
        return items
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None

async def search_files(creds, query):
    """
    Searches for files in Google Drive based on a query.

    Args:
        creds: Google OAuth credentials object.
        query: Search query string (e.g., "name='document.pdf'").

    Returns:
        A list of file dictionaries matching the query or None if an error occurred.
    """
    try:
        service = build('drive', 'v3', credentials=creds)
        results = service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        return items
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None

async def upload_file(creds, file_path, file_name, mime_type):
    """
    Uploads a file to Google Drive.

    Args:
        creds: Google OAuth credentials object.
        file_path: Local path to the file to upload.
        file_name: Name to give the file in Google Drive.
        mime_type: MIME type of the file.

    Returns:
        The uploaded file object or None if an error occurred.
    """
    try:
        service = build('drive', 'v3', credentials=creds)
        file_metadata = {'name': file_name}
        media = MediaFileUpload(file_path, mimetype=mime_type)
        file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        return file
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None
