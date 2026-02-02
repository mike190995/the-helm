import asyncio
import os
import httpx
from dotenv import load_dotenv

# Load env directly
load_dotenv()

async def debug_send():
    token = os.getenv("WHATSAPP_TOKEN")
    phone_id = os.getenv("PHONE_NUMBER_ID")
    recipient = "18683463916" # Hardcoded from logs
    
    print(f"Token: {token[:10]}...")
    print(f"Phone ID: {phone_id}")
    
    # DEBUGGING MODE: Audit the Token and WABA
    waba_id = "1263810868843895" # From your screenshot

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    async with httpx.AsyncClient() as client:
        print(f"\n--- 1. CHECKING TOKEN IDENTITY ---")
        try:
            resp = await client.get(f"https://graph.facebook.com/v21.0/me?fields=id,name,permissions", headers=headers)
            print(f"Status: {resp.status_code}")
            print(f"User Info: {resp.text}")
        except Exception as e:
            print(f"Error checking identity: {e}")

        print(f"\n--- 2. CHECKING WABA ACCESS (Phone Numbers) ---")
        try:
            resp = await client.get(f"https://graph.facebook.com/v21.0/{waba_id}/phone_numbers", headers=headers)
            print(f"Status: {resp.status_code}")
            data = resp.json()
            if "data" in data:
                print(f"Found {len(data['data'])} numbers:")
                for number in data["data"]:
                    print(f"- Number: {number.get('display_phone_number')} | ID: {number.get('id')} | Status: {number.get('quality_rating')}")
            else:
                print(f"Raw Response: {resp.text}")
        except Exception as e:
            print(f"Error checking WABA: {e}")
        # Try 1: Standard Payload
        payload = {
            "messaging_product": "whatsapp",
            "to": "18683463916",
            "type": "text",
            "text": {"body": "Debug Test Message - Final Check"}
        }
        
        print(f"Sending payload: {payload}")
        
        try:
            url = f"https://graph.facebook.com/v21.0/{os.getenv('PHONE_NUMBER_ID')}/messages"

            response = await client.post(url, headers=headers, json=payload)
            print(f"Status: {response.status_code}")
            print(f"Response Body: {response.text}") # Print full body to see the error message
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(debug_send())
