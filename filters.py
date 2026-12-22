"""Layer 2: rule-based filter (no AI, so it is free and fast)."""
import re

GREETING_START = re.compile(
    r"^(hi|hello|hey|hola|good (morning|afternoon|evening)|greetings)\b", re.I
)

SPAM_PATTERNS = [
    r"buy now", r"\d+% off", r"click here", r"subscribe", r"limited time",
    r"exclusive deal", r"you (have )?won", r"win a prize", r"free gift",
    r"newsletter", r"discount code", r"special offer",
]

# If any of these words appear, the message is a real request, not just a greeting.
ISSUE_WORDS = [
    "crash", "error", "bug", "fix", "pay", "charge", "refund", "bill",
    "invoice", "subscription", "add", "feature", "wish", "could you",
    "please", "issue", "problem", "not working", "cannot", "can't", "login",
    "app", "page", "account", "support", "help", "how", "can you", "love",
    "great", "slow", "export", "?",
]


def check_message(text: str):
    """Return (is_valid, reason). reason is empty when the message is valid."""
    t = text.strip()
    if not t:
        return False, "empty message"

    words = re.findall(r"[A-Za-z0-9']+", t)
    if len(words) <= 2:
        return False, "too short / single-word greeting"

    low = t.lower()
    for pattern in SPAM_PATTERNS:
        if re.search(pattern, low):
            return False, "spam / promotional message"

    if GREETING_START.match(t) and not any(w in low for w in ISSUE_WORDS):
        return False, "greeting only, no actual request"

    return True, ""
