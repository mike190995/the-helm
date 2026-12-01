# The Helm — Headless WhatsApp Front Desk & Multi-Agent Agency OS

[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![WhatsApp Cloud API](https://img.shields.io/badge/Channel-WhatsApp_Cloud_API-25D366?style=flat-square&logo=whatsapp)](https://developers.facebook.com/docs/whatsapp)
[![Google Vertex AI](https://img.shields.io/badge/AI-Google_Vertex_AI-4285F4?style=flat-square&logo=google-cloud)](https://cloud.google.com/vertex-ai)
[![Google Cloud Firestore](https://img.shields.io/badge/Memory-Cloud_Firestore-FFCA28?style=flat-square&logo=firebase)](https://cloud.google.com/firestore)
[![Docker](https://img.shields.io/badge/Deployment-Docker_/_Cloud_Run-2496ED?style=flat-square&logo=docker)](https://cloud.google.com/run)

**The Helm** is an autonomous, multi-agent conversational operating system built with **FastAPI**, **Google Vertex AI**, and **Cloud Firestore**, operating natively as a headless front-desk concierge inside **WhatsApp** — the primary business and consumer messaging platform across the Caribbean and Latin America.

---

### Architectural Motivation: WhatsApp as the Regional Operating System

In developing markets like the Caribbean (Trinidad & Tobago, Guyana, Jamaica, and the Eastern Caribbean), consumers and B2B clients rarely initiate inquiries through traditional web contact forms or portal ticketing systems. **Over 90% of business communication, quote negotiations, and customer support occurs directly within WhatsApp.**

Deploying standard web forms results in high drop-off and delayed response times. **The Helm** eliminates this friction by transforming WhatsApp into an automated, 24/7 autonomous front desk capable of conversational qualification, appointment booking, price quotations, and graceful human handoff.

---

### Multi-Agent Swarm Architecture

The Helm delegates incoming conversational turns to a specialized multi-agent hierarchy orchestrated through Vertex AI:

```mermaid
flowchart TD
    Customer["Client WhatsApp Message"] -->|"Webhook Event (POST)"| Ingress["FastAPI Webhook Gateway"]
    Ingress --> Dedupe{"Firestore Message Deduplication"}
    Dedupe -->|"New Turn"| Bosun["Bosun Agent (Orchestrator & Triage)"]
    Dedupe -->|"Duplicate Event"| Drop["200 OK (Drop)"]
    
    Bosun -->|"Prospect Inquiries & FAQs"| Lookout["Lookout Agent (Lead Intelligence)"]
    Bosun -->|"Calendar & Discovery Calls"| Navigator["Navigator Agent (Google Calendar Sync)"]
    Bosun -->|"Service Scoping & Pricing"| Quartermaster["Quartermaster Agent (Catalog & Scoping)"]
    
    Lookout --> Memory["Firestore Persistent Memory & Conversation State"]
    Navigator --> Memory
    Quartermaster --> Memory
    
    Memory --> Egress["WhatsApp Cloud API Client"]
    Egress --> Customer
```

#### Specialized Agent Roles
1. **The Bosun (Executive Orchestrator):** Analyzes conversational intent, sentiment, and context from Firestore conversation history; routes requests to specialized agents; enforces tone standards and Caribbean business etiquette.
2. **The Lookout (Lead & Prospect Intelligence):** Manages inbound customer discovery, answers technical and agency capability questions, and qualifies lead intent against service minimums.
3. **The Navigator (Scheduling & Calendar Concierge):** Integrates with Google Calendar API to check availability, propose meeting slots, and book discovery sessions directly inside the chat.
4. **The Quartermaster (Service Catalog & Quotations):** References live service pricing, deliverables, and production turnaround estimates to generate tailored conversational scopes.

---

### Core Technical Characteristics

- **Idempotent Webhook Processing:** Meta webhooks periodically resend identical payloads. The Helm uses Cloud Firestore transaction tokens (`is_message_processed`) to prevent duplicate AI generations and message spam.
- **Multimodal Message Support:** Ingests text, voice notes, and media attachments (`download_whatsapp_media`), transcribing and routing media attachments to multimodal Vertex AI models.
- **Persistent Conversation Memory:** Maintains multi-turn context per WhatsApp phone number (`get_firestore_history`), ensuring users never have to repeat project details across sessions.
- **Stateless Cloud Run Readiness:** Packaged in a minimal containerized environment with Google Cloud Secret Manager integration for zero-trust API credential retrieval.

---

### Project Structure

```
agency-os-backend/
├── app/
│   ├── agents/            # Multi-agent implementations
│   │   ├── bosun.py       # Conversational triage & orchestrator
│   │   ├── lookout.py     # Lead qualification & discovery
│   │   ├── navigator.py   # Calendar & appointment scheduling
│   │   └── quartermaster.py# Service catalog & pricing engine
│   ├── api/               # FastAPI route controllers
│   │   ├── webhook.py     # Meta WhatsApp Cloud API webhook handler
│   │   └── worker.py      # Background async task processor
│   ├── services/          # Third-party cloud service connectors
│   │   ├── ai.py          # Google Vertex AI client
│   │   ├── calendar.py    # Google Calendar integration
│   │   ├── secrets.py     # Cloud Secret Manager integration
│   │   ├── state.py       # Firestore conversation state store
│   │   └── whatsapp.py    # WhatsApp message dispatcher
│   ├── config.py          # Environment settings
│   └── main.py            # FastAPI entry point
├── Dockerfile             # Production container definition
└── requirements.txt       # Python dependencies
```

---

### Getting Started

1. **Clone & Configure Environment:**
   ```bash
   cp .env.example .env
   ```
   Provide:
   - `WHATSAPP_API_TOKEN` & `WHATSAPP_PHONE_NUMBER_ID`
   - `WHATSAPP_VERIFY_TOKEN` (for Meta webhook handshake)
   - `GOOGLE_CLOUD_PROJECT` & `FIRESTORE_DATABASE_ID`

2. **Run Locally:**
   ```bash
   cd agency-os-backend
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **Deploy to Google Cloud Run:**
   ```bash
   gcloud run deploy the-helm \
     --source=agency-os-backend \
     --region=us-east1 \
     --allow-unauthenticated \
     --set-secrets="WHATSAPP_API_TOKEN=whatsapp-api-token:latest,WHATSAPP_VERIFY_TOKEN=whatsapp-verify-token:latest"
   ```

---

<div align="center">
  <sub>Engineered for frictionless conversational commerce in messaging-first economies.</sub>
</div>
