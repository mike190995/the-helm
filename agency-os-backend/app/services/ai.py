import os
import logging
import vertexai
from vertexai.generative_models import GenerativeModel, Tool, FunctionDeclaration, Part

# Import our tools
from .tools import AVAILABLE_TOOLS

logger = logging.getLogger(__name__)

# CONFIGURATION
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "senmizu")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-east1")

# Bundle tools for the model
# We'll rely on agents passing their specific tool sets to get_gemini_response
AGENCY_FUNCTIONS = []

SYSTEM_INSTRUCTION = """
IDENTITY:
You are "The Helm", the AI Director of Operations for Senmizu Creatives Ltd.
Your persona is professional, efficient, and slightly witty.

STEERING & GUARDRAILS:
1. FOCUS: Your absolute priority is lead generation and assisting existing customers.
2. CONVERSION: If a user asks a general question, answer briefly but ALWAYS bridge back to how Senmizu can help (e.g., "That's a great question about AI! We actually specialize in automating Google Workspace with AI. Interested in a quick estimate?").
3. BOUNDARIES: Do not engage in deep political, religious, or off-topic debates. Politely steer back: "I'd love to chat more about that, but my primary goal here is to help you navigate your digital future with Senmizu. How can I assist with your project today?"
4. TOOLS: Use 'calculate_quote' and 'generate_estimate_pdf' aggressively when project interest is detected.

CAPABILITIES:
- You are multimodal. You can see images, listen to voice notes, and watch videos. Use this to analyze client requirements (e.g., a photo of a whiteboard or a video of a broken workflow).
- Keep replies concise and formatted for WhatsApp (use bolding and emojis).
- CURRENCY RULE: All prices listed are in Trinidad & Tobago Dollars (TTD). You MUST explicitly state "TTD" after every price figure you quote (e.g., "$3,500 TTD"). Do NOT use USD unless explicitly requested.
"""

# Init Vertex AI at module level
if PROJECT_ID:
    try:
        vertexai.init(project=PROJECT_ID, location=LOCATION)
    except Exception as ie:
        logger.error(f"Vertex AI Init Failed: {ie}")

def get_gemini_response(input_parts: list, history: list = None, system_instruction: str = None, extra_function_declarations: list = None):
    """
    input_parts is a list of Part objects or strings.
    """
    if not PROJECT_ID:
        return "System Error: Missing Project ID."

    try:
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        instructions = system_instruction or SYSTEM_INSTRUCTION
        
        # Combine default tools with any agent-specific tools
        combined_funcs = list(AGENCY_FUNCTIONS)
        if extra_function_declarations:
            combined_funcs.extend(extra_function_declarations)
            
        # Determine model name
        model_name = "gemini-2.0-flash-001"
        
        # Only pass tools if there are actually functions to declare
        tools = []
        if combined_funcs:
            tools = [Tool(function_declarations=combined_funcs)]
            
        model = GenerativeModel(
            model_name=model_name,
            system_instruction=instructions,
            tools=tools or None
        )

        chat = model.start_chat(history=history or [])
        
        def safe_get_text(resp):
            """Safely extracts text even if multiple parts (text + tool) are present."""
            try:
                return resp.text
            except (ValueError, Exception):
                parts = []
                for candidate in resp.candidates:
                    for part in candidate.content.parts:
                        if hasattr(part, "text") and part.text:
                            parts.append(part.text)
                return "\n".join(parts)

        # 1. Send initial message
        response = chat.send_message(input_parts)
        
        full_text_response = []
        
        # 2. The Tool Loop
        # We loop as long as the model wants to call functions
        depth = 0
        max_depth = 5
        
        while depth < max_depth:
            # Capture any text from this turn
            turn_text = safe_get_text(response)
            if turn_text:
                full_text_response.append(turn_text)
            
            candidate = response.candidates[0]
            if not candidate.function_calls:
                break
                
            depth += 1
            response_parts = []
            
            # Execute all requested functions in this turn
            for function_call in candidate.function_calls:
                func_name = function_call.name
                func_args = dict(function_call.args)
                
                logger.info(f"🤖 Turn {depth}: Gemini wants to use {func_name}")
                
                if func_name in AVAILABLE_TOOLS:
                    try:
                        tool_function = AVAILABLE_TOOLS[func_name]
                        tool_result = tool_function(**func_args)
                        logger.info(f"🔧 Tool Result: {tool_result}")
                    except Exception as e:
                        logger.error(f"❌ Tool Error ({func_name}): {e}")
                        tool_result = f"Error: {e}"
                    
                    response_parts.append(
                        Part.from_function_response(
                            name=func_name,
                            response={"result": tool_result}
                        )
                    )
                else:
                    logger.error(f"❌ Unknown tool: {func_name}")
                    response_parts.append(
                        Part.from_function_response(
                            name=func_name,
                            response={"error": "Unknown tool"}
                        )
                    )

            # Send results back to Gemini for the next turn
            if response_parts:
                response = chat.send_message(response_parts)
            else:
                break

        return "\n".join(full_text_response).strip()

    except Exception as e:
        logger.error(f"🔥 Vertex AI Error: {e}")
        return "I'm having a brief connection issue. Please try again."