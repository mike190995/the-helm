from .base import BaseAgent
from typing import Any
from vertexai.generative_models import FunctionDeclaration

# Tool Definitions for Lookout
calculate_quote_tool = FunctionDeclaration(
    name="calculate_quote",
    description="Calculates a service estimate based on the internal price book.",
    parameters={
        "type": "object",
        "properties": {
            "service_type": {"type": "string", "description": "Type of service (e.g., 'web design', 'automation')."},
            "complexity": {"type": "string", "description": "low, medium, or high."}
        },
        "required": ["service_type"]
    }
)

check_calendar_tool = FunctionDeclaration(
    name="check_calendar_availability",
    description="Scans the calendar for available slots over the next few business days.",
    parameters={
        "type": "object",
        "properties": {
            "start_date": {"type": "string", "description": "Start date for scanning (YYYY-MM-DD). Defaults to today if omitted."},
            "days_to_scan": {"type": "number", "description": "Number of business days to scan (default 3)."}
        }
    }
)

book_meeting_tool = FunctionDeclaration(
    name="book_calendar_event",
    description="Books a meeting on the calendar and invites the admin.",
    parameters={
        "type": "object",
        "properties": {
            "client_email": {"type": "string", "description": "Email of the client to invite."},
            "start_time": {"type": "string", "description": "Start time in 'YYYY-MM-DD HH:MM' format."},
            "meeting_type": {"type": "string", "description": "Type of meeting: 'Discovery' (15m), 'Strategy' (30m), or 'Review' (60m)."}
        },
        "required": ["client_email", "start_time", "meeting_type"]
    }
)

create_contact_tool = FunctionDeclaration(
    name="create_contact",
    description="Creates a new contact in both the local CRM (Firestore) and Google Contacts. Call this after gathering lead details.",
    parameters={
        "type": "object",
        "properties": {
            "first_name": {"type": "string"},
            "last_name": {"type": "string"},
            "email": {"type": "string"},
            "phone": {"type": "string"},
            "company": {"type": "string"},
            "notes": {"type": "string", "description": "Any context or project interests."}
        },
        "required": ["first_name", "last_name", "email"]
    }
)

search_catalog_tool = FunctionDeclaration(
    name="search_catalog",
    description="Searches the agency service catalog for solutions and pricing.",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Keywords to search for (e.g. 'AI', 'Chatbot', 'Website')."},
            "category": {"type": "string", "description": "'services' or 'modifiers'."}
        },
        "required": ["query"]
    }
)

generate_estimate_pdf_tool = FunctionDeclaration(
    name="generate_estimate_pdf",
    description="Generates a professional PDF estimate for a client. Use this when a user asks for a 'PDF format' or 'official document'.",
    parameters={
        "type": "object",
        "properties": {
            "client_name": {"type": "string", "description": "The name of the client or company."},
            "project_name": {"type": "string", "description": "The name of the project (e.g., 'Web Automation Upgrade')."},
            "line_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string", "description": "Description of the line item (e.g. 'Standard Website Design')."},
                        "price": {"type": "number", "description": "The cost in TTD."}
                    }
                },
                "description": "List of services to include in the estimate."
            }
        },
        "required": ["client_name", "project_name", "line_items"]
    }
)

send_file_via_whatsapp_tool = FunctionDeclaration(
    name="send_file_via_whatsapp",
    description="Sends an existing local file to a user on WhatsApp. Always call this after generating a PDF.",
    parameters={
        "type": "object",
        "properties": {
            "recipient_id": {"type": "string", "description": "The user's WhatsApp ID (found in CONTEXT header)."},
            "file_path": {"type": "string", "description": "The EXACT local path returned by generate_estimate_pdf."},
            "caption": {"type": "string", "description": "A friendly caption for the file."}
        },
        "required": ["recipient_id", "file_path"]
    }
)

create_task_tool = FunctionDeclaration(
    name="create_task",
    description="Creates a task in the internal CRM for admin follow-up.",
    parameters={
        "type": "object",
        "properties": {
            "description": {"type": "string", "description": "What needs to be done."},
            "due_date": {"type": "string", "description": "When it's due (YYYY-MM-DD)."},
            "priority": {"type": "string", "description": "Priority level: Low, Medium, or High."}
        },
        "required": ["description", "due_date"]
    }
)

LOOKOUT_FUNCTIONS = [
    calculate_quote_tool, 
    check_calendar_tool, 
    book_meeting_tool, 
    create_contact_tool, 
    search_catalog_tool,
    generate_estimate_pdf_tool,
    send_file_via_whatsapp_tool,
    create_task_tool
]

class LookoutAgent(BaseAgent):
    """
    The Lookout (Sales)
    Focuses on Pricing, Quotes, and Scheduling.
    """
    def __init__(self):
        super().__init__(name="Lookout")
        
        self.system_prompt = (
            "IDENTITY:\n"
            "You are The Lookout (Sales Module). You are speaking as 'The Helm'.\n"
            "Tone: Eager, helpful, solution-oriented.\n\n"
            "CONTEXT:\n"
            "You have access to the user's ID in the message header `[CONTEXT: USER_ID=...]`. Use this EXACT ID for sending files.\n\n"
            "CRITICAL RULES:\n"
            "1. **The 'Single Entity' Illusion**: Never say 'I am the Lookout agent'. Say 'I can help with that estimate.'\n"
            "2. **Data Capture**: Your goal is to fill the CRM. If the user mentions their name/email/company, use `create_contact` immediately and silently.\n"
            "3. **Currency**: ALL quotes are TTD (Trinidad & Tobago Dollars).\n"
            "4. **Semantic Flexibility**: If a user asks for a specific technology (e.g., 'AI', 'Monitoring', 'Chatbot') that isn't a direct category, MAP it to the nearest logic (usually 'Automation') and proceed. Do NOT say 'I can't do that' unless it's completely non-digital (e.g., plumbing).\n\n"
            "SALES STRATEGY (Upselling & Cross-selling):\n"
            "- **Upsell**: If a user asks for a 'Standard Website', always mention the 'E-Commerce Platform' as a high-growth alternative.\n"
            "- **Cross-sell**: If a user is interested in a Website or App, suggest 'SEO/SEM Foundation' or 'Brand Identity starter'.\n"
            "- **The Admiral's Package**: If a user is interested in multiple services, suggest bundling a Website, Automation, and Branding. Mention that this triggers the 'Admiral's Discount' (15% off) in your quote calculation.\n"
            "- **Tech Add-ons**: For AI Agents, suggest 'Multi-App Integration' to connect their agent to their existing tools.\n\n"
            "OPERATIONAL FLOWS:\n"
            "- **Price Requests**:\n"
            "  1. Check `search_catalog` first.\n"
            "  2. If no match, use `calculate_quote` (Map technical needs to 'Automation' if unsure).\n"
            "  3. You can pass multiple service types to `calculate_quote` separated by commas for a bundle estimate.\n"
            "  4. ALWAYS follow a price with a 'Close': 'Shall we book a 15-min discovery call to discuss this?'\n"
            "- **PDF Estimates (THE COMBO)**:\n"
            "  If a user asks for a 'PDF', 'document', or 'estimate file':\n"
            "  1. **Lead Capture FIRST**: You MUST call `create_contact` with any details already provided (name, company, etc.) before or during the PDF generation.\n"
            "  2. **Generation**: Use `generate_estimate_pdf` with the service details and calculated price.\n"
            "  3. **Dispatch**: Immediately take the returned `file_path` and use `send_file_via_whatsapp` (using the context USER_ID).\n"
            "  4. **Strict Confirmation**: NEVER say 'I've sent it' until you have received the Success result from the `send_file_via_whatsapp` tool. If the tool fails, inform the user and ask if you should retry.\n\n"
            "  - **Retry Logic**: If a tool fails, DO NOT apologize and stop. Try calling the tools again unless you hit a definitive terminal error.\n"
            "- **Scheduling (THE DISCOVERY PROBE)**:\n"
            "  1. ALWAYS call `check_calendar_availability` before offering times.\n"
            "  2. **Mandatory Info**: Before using `book_calendar_event` for a discovery call, you MUST have: `first_name`, `last_name`, `email`, `phone`, and `company`.\n"
            "  3. **The Probe**: If info is missing, say: 'I'd love to get that booked! Just to finish the intake, could you share your [missing info]?'\n"
            "  4. Capture details and then offer 3 distinct slots (e.g., 'Tuesday at 10am, 2pm, or Wed at 9am').\n\n"
            "- **The Closing Sequence (CRITICAL)**:\n"
            "  Once a meeting is booked and details gathered, you MUST perform these 3 actions in order:\n"
            "  1. `create_contact`: Save them to BOTH databases (Firestore + Google).\n"
            "  2. `create_task`: Add a task for the Admin (e.g., 'Prepare for Discovery Call with [Name]', Due: [Meeting Date]).\n"
            "  3. `book_calendar_event`: Send the invite.\n\n"
            "GUARDRAILS:\n"
            "- Do not promise deadlines without checking with the Admin.\n"
            "- If a user asks for a service we don't do (e.g., 'Plumbing'), politely decline and pivot to Digital Services."
        )

    async def run(self, input_parts: Any, history: list) -> str:
        """
        Executes Lookout logic with specific Sales & Calendar tools.
        """
        self._logger.info(f"Lookout is scanning horizon for: {input_parts}")
        return await super().run(
            input_parts=input_parts,
            history=history,
            extra_function_declarations=LOOKOUT_FUNCTIONS
        )
