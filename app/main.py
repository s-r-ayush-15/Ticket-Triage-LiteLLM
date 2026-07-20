import os
from fastapi import FastAPI
from pydantic import BaseModel
import openai
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="ticket-triage")

client = openai.OpenAI(
    api_key=os.environ.get("LITELLM_MASTER_KEY", "sk-test-1234"),
    base_url=os.environ.get("LITELLM_BASE_URL", "http://localhost:4000"),
)

class TicketRequest(BaseModel):
    ticket_text: str

def call(model_name: str, prompt: str) -> tuple[str, str]:
    response = client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content, response.model

@app.post("/process-ticket")
def process_ticket(req: TicketRequest):
    classification, classifier_model = call(
        "ticket-classifier",
        f"Classify the following support ticket. Respond ONLY in the format "
        f"'Category: <category>, Urgency: <low/medium/high>'. Do not write a reply.\n\n"
        f"Ticket: {req.ticket_text}"
    )

    summary, summarizer_model = call(
        "ticket-summarizer",
        f"Summarize the following support ticket in exactly one sentence, "
        f"describing what the customer's issue is. Do not write a reply or apology.\n\n"
        f"Ticket: {req.ticket_text}"
    )

    draft_reply, drafter_model = call(
        "reply-drafter",
        f"Write an empathetic, professional support reply to this ticket:\n\n{req.ticket_text}"
    )

    return {
        "classification": {"result": classification, "model_used": classifier_model},
        "summary": {"result": summary, "model_used": summarizer_model},
        "draft_reply": {"result": draft_reply, "model_used": drafter_model},
    }

@app.get("/health")
def health():
    return {"status": "ok"}