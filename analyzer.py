"""Layer 3: AI analysis with Gemini. Includes an offline mock mode for testing."""
import json
import os
import re

MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """You are a customer support ticket analyst.
Analyze the customer message and return ONLY a valid JSON object, with no extra text.

Fields:
- "category": one of "Bug Report", "Feature Request", "Billing Issue", "General Inquiry", "Feedback"
- "priority": one of "Low", "Medium", "High", "Urgent"
- "sentiment": one of "Positive", "Neutral", "Negative"
- "product": the main product or feature mentioned (e.g. "Payment Page"), or "Not mentioned"
- "auto_reply": a short, polite reply (2-3 sentences) addressed to the customer

Priority rules:
- Urgent: crashes, payment failures, data loss, "ASAP", customer fully blocked
- High: billing errors, important feature broken, time-sensitive need
- Medium: feature requests, normal questions
- Low: general praise or minor feedback

The message may be in English, Urdu or Hindi (Roman script). Reply in the customer's language."""


def analyze_with_gemini(message: str) -> dict:
    from google import genai

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")

    client = genai.Client(api_key=api_key)
    response = client.interactions.create(
        model=MODEL,
        input=f"{SYSTEM_PROMPT}\n\nCustomer message:\n{message}",
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": ["Bug Report", "Feature Request", "Billing Issue", "General Inquiry", "Feedback"],
                    },
                    "priority": {"type": "string", "enum": ["Low", "Medium", "High", "Urgent"]},
                    "sentiment": {"type": "string", "enum": ["Positive", "Neutral", "Negative"]},
                    "product": {"type": "string"},
                    "auto_reply": {"type": "string"},
                },
                "required": ["category", "priority", "sentiment", "product", "auto_reply"],
                "additionalProperties": False,
            },
        },
    )
    if not response.output_text:
        raise ValueError("Gemini returned no text")
    return extract_json(response.output_text)


def extract_json(text: str) -> dict:
    """Parse JSON even if the model wrapped it in extra text."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.S)
        if not match:
            raise ValueError("no JSON found in model output")
        return json.loads(match.group(0))


def analyze_mock(message: str) -> dict:
    """Keyword-based stand-in so the pipeline can be tested without an API key."""
    low = message.lower()
    if any(k in low for k in ["charged", "refund", "invoice", "billing"]):
        cat, pri = "Billing Issue", "High"
    elif any(k in low for k in ["crash", "error", "not working", "cannot"]):
        cat, pri = "Bug Report", "Urgent" if ("crash" in low or "asap" in low) else "High"
    elif any(k in low for k in ["add ", "would be awesome", "wish"]):
        cat, pri = "Feature Request", "Medium"
    elif any(k in low for k in ["love", "great work"]):
        cat, pri = "Feedback", "Low"
    else:
        cat, pri = "General Inquiry", "Medium"
    neg = any(k in low for k in ["crash", "error", "cannot", "not working", "charged"])
    pos = any(k in low for k in ["love", "awesome", "great"])
    return {
        "category": cat, "priority": pri,
        "sentiment": "Negative" if neg else "Positive" if pos else "Neutral",
        "product": "Not mentioned",
        "auto_reply": "Thank you for contacting us. Our team will review your message and get back to you soon.",
    }
