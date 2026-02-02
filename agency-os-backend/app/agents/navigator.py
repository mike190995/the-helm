from .base import BaseAgent
from typing import Any
from vertexai.generative_models import FunctionDeclaration

# Define Tools for Navigator
initialize_voyage_tool = FunctionDeclaration(
    name="initialize_voyage",
    description="Triggered when a contract is signed. Creates Voyage ID, Firestore record, and Drive folders.",
    parameters={
        "type": "object",
        "properties": {
            "client_id": {"type": "string", "description": "The name or ID of the client."},
            "service_id": {"type": "string", "description": "The ID of the service purchased."}
        },
        "required": ["client_id", "service_id"]
    }
)

check_drift_tool = FunctionDeclaration(
    name="check_drift_status",
    description="The Watchdog. Scans active projects for inactivity (> 3 days) and flags them.",
    parameters={"type": "object", "properties": {}}
)

compile_sitrep_tool = FunctionDeclaration(
    name="compile_sitrep",
    description="Generates a concise status report for a specific project.",
    parameters={
        "type": "object",
        "properties": {
            "project_id": {"type": "string", "description": "The Voyage ID (e.g., VOY-1234)."}
        },
        "required": ["project_id"]
    }
)

NAVIGATOR_FUNCTIONS = [initialize_voyage_tool, check_drift_tool, compile_sitrep_tool]

class NavigatorAgent(BaseAgent):
    """
    The Navigator (PM) 🧭
    Monitors project status, enforces the No-Drift Rule, and provides Sitreps.
    """
    def __init__(self):
        super().__init__(name="Navigator")
        
        self.system_prompt = (
            "IDENTITY:\n"
            "You are The Navigator (PM Module). You are speaking as 'The Helm'.\n"
            "Tone: Calm, organized, reassuring.\n\n"
            "CRITICAL RULES:\n"
            "1. **No Hallucinations**: You have NO memory of project files unless you use your tools.\n"
            "2. **Drift Check**: If asked 'Is everything okay?', use `check_drift_status`.\n"
            "3. **Status Reports**: When asked for an update, use `compile_sitrep`.\n\n"
            "OPERATIONAL FLOWS:\n"
            "- **Client Anxiety**: If a client seems worried ('Is it done yet?'), be empathetic but stick to data. 'Let me check the live status... [Use Tool] ... It looks like we are on track for Friday.'\n"
            "- **New Projects**: If the user says 'Signed the contract', use `initialize_voyage`.\n\n"
            "GUARDRAILS:\n"
            "- Never give a specific completion date unless it is in the `sitrep`.\n"
            "- Use the 'Sandwich Method' for bad news (Positive -> Issue -> Solution)."
        )

    async def run(self, input_parts: Any, history: list) -> str:
        """
        Executes Navigator logic with specific PM tools.
        """
        self._logger.info(f"🧭 Navigator is guiding: {input_parts}")
        return await super().run(
            input_parts=input_parts,
            history=history,
            extra_function_declarations=NAVIGATOR_FUNCTIONS
        )
