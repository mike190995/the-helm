
import os
import datetime
import json
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build

load_dotenv()

def diagnostic_dwd():
    file_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    admin_email = os.getenv("CALENDAR_ADMIN_EMAIL")
    scopes = ['https://www.googleapis.com/auth/calendar']
    
    print(f"DIAG: File Path: {file_path}")
    print(f"DIAG: Admin Email (Subject): {admin_email}")
    
    try:
        creds = service_account.Credentials.from_service_account_file(file_path, scopes=scopes)
        delegated_creds = creds.with_subject(admin_email)
        service = build('calendar', 'v3', credentials=delegated_creds)
        
        print("DIAG: Attempting to list calendar list for admin...")
        res = service.calendarList().list().execute()
        print("DIAG: Success! Found calendars.")
    except Exception as e:
        print(f"DIAG: DWD Failed: {e}")

if __name__ == "__main__":
    diagnostic_dwd()
