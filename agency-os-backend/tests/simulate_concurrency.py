import asyncio
import httpx
import time

async def send_message(client, msg):
    print(f"🚀 Sending: '{msg}'")
    start = time.time()
    # Replace with your actual local webhook URL
    url = "http://127.0.0.1:8000/webhook"
    
    # Minimal WhatsApp-style payload
    payload = {
        "entry": [{
            "changes": [{
                "value": {
                    "messages": [{
                        "from": "123456789",
                        "type": "text",
                        "text": {"body": msg}
                    }]
                }
            }]
        }]
    }
    
    try:
        response = await client.post(url, json=payload)
        duration = time.time() - start
        print(f"✅ Received: '{msg}' in {duration:.2f}s (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Failed: '{msg}' - {e}")

async def main():
    async with httpx.AsyncClient(timeout=30.0) as client:
        # We send 3 messages simultaneously. 
        # If the server is blocking, they will finish sequentially (e.g., 3s, 6s, 9s).
        # If non-blocking, they should all finish around the same time (e.g., ~3-4s).
        tasks = [
            send_message(client, "Hello, who are you?"),
            send_message(client, "I need a quote for a website."),
            send_message(client, "Is my project on track?")
        ]
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
