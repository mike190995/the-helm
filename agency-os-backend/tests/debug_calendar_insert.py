
import os
import datetime
from dotenv import load_dotenv
from googleapiclient.discovery import build
from google.oauth2 import service_account

load_dotenv()

def debug_insert():
    file_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    scopes = ['https://www.googleapis.com/auth/calendar']
    creds = service_account.Credentials.from_service_account_file(file_path, scopes=scopes)
    service = build('calendar', 'v3', credentials=creds)
    
    calendar_id = os.getenv("GOOGLE_CALENDAR_ID")
    print(f"USING_CALENDAR: {calendar_id}")
    
    # Test 1: No Attendees
    event_no_att = {
        'summary': 'Debug Event (No Attendees)',
        'start': {'dateTime': (datetime.datetime.utcnow() + datetime.timedelta(days=1)).isoformat() + 'Z'},
        'end': {'dateTime': (datetime.datetime.utcnow() + datetime.timedelta(days=1, hours=1)).isoformat() + 'Z'},
    }
    
    print("TEST_1: Insert WITHOUT attendees...")
    try:
        res = service.events().insert(calendarId=calendar_id, body=event_no_att).execute()
        print(f"TEST_1_SUCCESS: {res.get('id')}")
    except Exception as e:
        print(f"TEST_1_FAILED: {e}")

    # Test 3: Primary (SA's own) calendar with attendees
    print("TEST_3: Insert into SA'S 'primary' calendar WITH attendees...")
    event_sa_primary = {
        'summary': 'Debug Event (SA Primary)',
        'start': {'dateTime': (datetime.datetime.utcnow() + datetime.timedelta(days=1, hours=2)).isoformat() + 'Z'},
        'end': {'dateTime': (datetime.datetime.utcnow() + datetime.timedelta(days=1, hours=3)).isoformat() + 'Z'},
        'attendees': [
            {'email': 'hello@senmizu.com'},
            {'email': 'mike190995@gmail.com'}
        ]
    }
    try:
        res = service.events().insert(calendarId='primary', body=event_sa_primary).execute()
        print(f"TEST_3_SUCCESS: {res.get('id')}")
    except Exception as e:
        print(f"TEST_3_FAILED: {e}")

if __name__ == "__main__":
    debug_insert()
