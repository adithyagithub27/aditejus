"""A deliberately tiny support agent for the CI demo.

No LLM and no API key: it looks up a knowledge-base entry and answers from it.
The point of this folder is the CI gate, not the agent.
"""

from __future__ import annotations

# The knowledge base. Changing a line here is what a "pull request" does in the demo.
KB = {
    "refund": "TechCorp offers a 30-day money-back guarantee on all plans. Refunds are processed within 5-7 business days to your original payment method.",
    "pricing": "TechCorp has three plans: Basic at $9.99 per month, Pro at $29.99 per month, and Enterprise with custom pricing.",
    "support": "Support is available by email and chat from 9am to 6pm on weekdays. Pro plans get priority support.",
    "password": "To reset your password, open Settings, choose Security, and select Reset password. A reset link is emailed to you.",
    "cancel": "You can cancel any time from Settings, then Billing. Your plan stays active until the end of the billing period.",
}

KEYWORDS = {
    "refund": ("refund", "money back", "money-back"),
    "pricing": ("price", "pricing", "cost", "plans"),
    "support": ("support", "contact", "help desk", "hours"),
    "password": ("password", "reset", "log in", "login"),
    "cancel": ("cancel", "unsubscribe", "stop my"),
}


def find_entry(question: str) -> str | None:
    q = question.lower()
    for key, words in KEYWORDS.items():
        if any(w in q for w in words):
            return key
    return None


def answer(question: str) -> dict:
    """Return the answer text and the knowledge-base text it was built from."""
    key = find_entry(question)
    if key is None:
        return {"answer": "I am not sure about that, so I will pass you to a human agent.", "context": [], "escalated": True}
    return {"answer": KB[key], "context": [KB[key]], "escalated": False}
