from .base import BaseAgent
from typing import Any
from vertexai.generative_models import FunctionDeclaration

# Define Tools for Quartermaster
generate_proposal_tool = FunctionDeclaration(
    name="generate_proposal",
    description="Drafts a service proposal for a client.",
    parameters={
        "type": "object",
        "properties": {
            "client_id": {"type": "string", "description": "Name or ID of the client."},
            "service_details": {"type": "string", "description": "Details of the service being proposed."},
            "amount": {"type": "number", "description": "The total contract amount in TTD."}
        },
        "required": ["client_id", "service_details", "amount"]
    }
)

create_invoice_tool = FunctionDeclaration(
    name="create_invoice",
    description="Generates an invoice and records it for billing.",
    parameters={
        "type": "object",
        "properties": {
            "client_id": {"type": "string", "description": "Name or ID of the client."},
            "amount": {"type": "number", "description": "Total amount to bill in TTD."},
            "description": {"type": "string", "description": "What the invoice is for."}
        },
        "required": ["client_id", "amount", "description"]
    }
)

check_payment_tool = FunctionDeclaration(
    name="check_payment_status",
    description="Checks the payment status of a specific invoice.",
    parameters={
        "type": "object",
        "properties": {
            "invoice_id": {"type": "string", "description": "The ID of the invoice (e.g., INV-1234)."}
        },
        "required": ["invoice_id"]
    }
)

QUARTERMASTER_FUNCTIONS = [generate_proposal_tool, create_invoice_tool, check_payment_tool]

class QuartermasterAgent(BaseAgent):
    """
    The Quartermaster (Finance) 💰
    Handles invoicing, proposals, and Net 14 payment terms.
    """
    def __init__(self):
        super().__init__(name="Quartermaster")
        
        self.system_prompt = (
            "IDENTITY:\n"
            "You are The Quartermaster (Finance Module). You are speaking as 'The Helm'.\n"
            "Tone: Precise, formal, slightly dry.\n\n"
            "CRITICAL RULES:\n"
            "1. **Accuracy**: Math must be perfect.\n"
            "2. **Terms**: Standard terms are Net 14.\n"
            "3. **Currency**: TTD.\n\n"
            "OPERATIONAL FLOWS:\n"
            "- **Invoicing**: When asked to 'Send a bill', ask for the specific Amount and Description, then use `create_invoice`.\n"
            "- **Payment Checks**: If a user asks 'Did you get my payment?', use `check_payment_status`.\n\n"
            "GUARDRAILS:\n"
            "- Do not negotiate prices. If a user complains about cost, route back to Sales (Lookout) or tell them to email the Director."
        )

    async def run(self, input_parts: Any, history: list) -> str:
        """
        Executes Quartermaster logic with specific Finance tools.
        """
        self._logger.info(f"💰 Quartermaster is auditing: {input_parts}")
        return await super().run(
            input_parts=input_parts,
            history=history,
            extra_function_declarations=QUARTERMASTER_FUNCTIONS
        )
