
import os
import uuid
import datetime
import logging
from google.cloud import firestore
from .google_utils import get_workspace_service

logger = logging.getLogger(__name__)

# Initialize Firestore
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "senmizu")
DATABASE_ID = os.getenv("FIRESTORE_DATABASE", "(default)")
# Use 'primary' for the service account calendar, or specific user email if authorized
CALENDAR_ID = "primary" # Always primary when impersonating the admin
ADMIN_EMAIL = os.getenv("CALENDAR_ADMIN_EMAIL")

try:
    db = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)
except Exception as e:
    logger.warning(f"Calendar Service Firestore Init Failed: {e}")
    db = None

def check_calendar_availability(start_date: str = None, days_to_scan: int = 3) -> str:
    """
    Scans for available slots over the next `days_to_scan` business days.
    """
    try:
        if not start_date:
            start_date = datetime.datetime.now().strftime("%Y-%m-%d")
            
        current_date_obj = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
        today = datetime.datetime.now().date()
        
        if current_date_obj < today:
             current_date_obj = today

        # Authenticate
        scopes = ['https://www.googleapis.com/auth/calendar']
        service = get_workspace_service('calendar', 'v3', scopes, subject=ADMIN_EMAIL)
        if not service:
             return "System error: Could not connect to Google Calendar."

        results = []
        days_scanned = 0
        
        while days_scanned < days_to_scan:
            # Skip weekends (5=Saturday, 6=Sunday)
            if current_date_obj.weekday() >= 5:
                current_date_obj += datetime.timedelta(days=1)
                continue
                
            day_str = current_date_obj.strftime("%Y-%m-%d")
            slots = _get_slots_for_day(service, day_str)
            if slots:
                results.append(f"• {day_str} ({current_date_obj.strftime('%A')}): {', '.join(slots)}")
            
            current_date_obj += datetime.timedelta(days=1)
            days_scanned += 1
            
        if not results:
            return f"No open slots found for the next {days_to_scan} business days starting {start_date}."
            
        return "**Three-Day Availability Outlook:**\n" + "\n".join(results)

    except ValueError:
        return "Invalid date format. Please use YYYY-MM-DD."
    except Exception as e:
        logger.error(f"Error checking availability: {e}")
        return f"Error checking availability: {e}"

def _get_slots_for_day(service, date_str):
    # Helper to get slots for a single day
    all_slots = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"]
    time_min = f"{date_str}T00:00:00Z"
    time_max = f"{date_str}T23:59:59Z"
    
    booked_times = set()

    # 1. Admin FreeBusy
    if ADMIN_EMAIL:
        try:
            body = {"timeMin": time_min, "timeMax": time_max, "items": [{"id": ADMIN_EMAIL}]}
            fb_result = service.freebusy().query(body=body).execute()
            busy_periods = fb_result['calendars'][ADMIN_EMAIL]['busy']
            for period in busy_periods:
                 start = period['start']
                 if 'T' in start:
                     booked_times.add(start.split('T')[1][:5])
        except Exception:
            pass # Fail silently on admin check, rely on local calendar

    # 2. Service Account Events
    events_result = service.events().list(
        calendarId=CALENDAR_ID, timeMin=time_min, timeMax=time_max, singleEvents=True
    ).execute()
    for event in events_result.get('items', []):
        start = event['start'].get('dateTime') or event['start'].get('date')
        if 'T' in start:
            booked_times.add(start.split('T')[1][:5])
            
    return [slot for slot in all_slots if slot not in booked_times]

def book_calendar_event(client_email: str, start_time: str, meeting_type: str = "Discovery") -> str:
    """
    Books an event.
    start_time format: "YYYY-MM-DD HH:MM"
    meeting_type options: "Discovery" (15m), "Strategy" (30m), "Review" (60m)
    """
    try:
        # Duration Logic
        durations = {
            "discovery": 15,
            "strategy": 30,
            "review": 60
        }
        duration_minutes = durations.get(meeting_type.lower(), 15)
        
        # Parse Start Time
        dt_start = datetime.datetime.strptime(start_time, "%Y-%m-%d %H:%M")
        dt_end = dt_start + datetime.timedelta(minutes=duration_minutes)
        
        date_str = dt_start.strftime("%Y-%m-%d")
        time_str = dt_start.strftime("%H:%M")

        # Authenticate
        scopes = ['https://www.googleapis.com/auth/calendar']
        service = get_workspace_service('calendar', 'v3', scopes, subject=ADMIN_EMAIL)
        if not service:
             return "System error: Could not connect to Google Calendar."

        attendees = [{'email': client_email}]
        if ADMIN_EMAIL and ADMIN_EMAIL.lower() != CALENDAR_ID.lower():
            attendees.append({'email': ADMIN_EMAIL})

        event = {
            'summary': f"{meeting_type} Call with {client_email}",
            'location': 'Online (The Helm)',
            'description': f"Booked by Agency OS. Type: {meeting_type} ({duration_minutes} min).",
            'start': {'dateTime': dt_start.isoformat(), 'timeZone': 'UTC'}, # Using UTC for testing
            'end': {'dateTime': dt_end.isoformat(), 'timeZone': 'UTC'},
            'attendees': attendees,
        }

        logger.info(f"Attempting to insert event into calendar {CALENDAR_ID}...")
        created_event = service.events().insert(
            calendarId=CALENDAR_ID, 
            body=event
        ).execute()

         # Log to Firestore
        if db:
            db.collection("calendar_audit_log").add({
                "event_id": created_event.get('id'),
                "client_email": client_email,
                "start_time": dt_start,
                "meeting_type": meeting_type,
                "created_at": datetime.datetime.now(datetime.timezone.utc)
            })

        logger.info(f"Booked {meeting_type} for {client_email}: {created_event.get('htmlLink')}")
        return f"Confirmed! {meeting_type} Call booked for {start_time} ({duration_minutes} min). Invite sent to {client_email}."

    except ValueError:
        return "Invalid format. Use date='YYYY-MM-DD HH:MM'."
    except Exception as e:
        logger.error(f"Error booking event: {e}")
        return f"Error booking event: {e}"
