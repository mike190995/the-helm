import os
import sys
import datetime
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Add the project root to the python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.calendar import check_calendar_availability, book_calendar_event

def test_calendar():
    print("START_TEST")
    
    # 1. Test Availability Scan
    print("STEP_1_START")
    try:
        avail_response = check_calendar_availability(days_to_scan=2)
        print("STEP_1_RESULT:")
        print(avail_response)
    except Exception as e:
        print(f"STEP_1_EXCEPTION: {e}")
    
    # 2. Test Booking (Single Slot)
    print("STEP_2_START")
    dummy_email = "test-client@example.com"
    future_dt = datetime.datetime.now() + datetime.timedelta(days=2)
    slot_time = future_dt.strftime("%Y-%m-%d 10:00")
    
    print(f"STEP_2_BOOKING_WITH_ATTENDEES: {slot_time}")
    try:
        book_response = book_calendar_event(dummy_email, slot_time, "Discovery")
        print("STEP_2_RESULT:")
        print(book_response)
    except Exception as e:
        print(f"STEP_2_EXCEPTION: {e}")
    
    print("END_TEST")

if __name__ == "__main__":
    test_calendar()
