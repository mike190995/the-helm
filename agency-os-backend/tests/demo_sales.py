
import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.agents.lookout import LookoutAgent

async def demo_upsell():
    print("--- 🔭 Lookout Sales Demo ---")
    agent = LookoutAgent()
    
    # 1. Simple inquiry
    print("\nUSER: I need a basic business website.")
    response1 = await agent.run("I need a basic business website.", history=[])
    print(f"LOOKOUT: {response1}")
    
    # 2. Bundle request
    print("\nUSER: That sounds good. What if I add SEO and a chatbot?")
    response2 = await agent.run("That sounds good. What if I add SEO and a chatbot?", history=[])
    print(f"LOOKOUT: {response2}")

if __name__ == "__main__":
    asyncio.run(demo_upsell())
