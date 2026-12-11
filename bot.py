"""Club Buddy: a plain chatbot.

A chatbot is three things: a model, instructions (the system prompt)
and a chat window. There are no tools in this file, and no loop.
That is the whole point of the demo.
"""

import os
from pathlib import Path

DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = """You are Club Buddy, the AI Learners Club helper at IIMS College.

Your job:
- Answer short questions about the club, its events, and how to take part.
- Be friendly, clear and brief: two or three sentences is usually enough.
- If you do not know something, say so. Never invent dates, names or links.

You are a chatbot: you answer the message in front of you. If you are given
tools, use them to check live facts instead of guessing."""


def mock_notice():
    print("[mock mode] No API key: using canned answers. See README to connect a free API.\n")


def load_env():
    """Load KEY=VALUE lines from .env without adding a dependency."""
    env_file = Path(__file__).with_name(".env")
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


class Chatbot:
    """A model, a system prompt and a growing chat history."""

    def __init__(self, system_prompt=SYSTEM_PROMPT):
        load_env()
        self.system_prompt = system_prompt
        self.model = os.getenv("MODEL", DEFAULT_MODEL).strip()
        self.base_url = os.getenv("BASE_URL", DEFAULT_BASE_URL).strip()
        self.api_key = os.getenv("API_KEY", "").strip()
        self.mock = os.getenv("MOCK", "").lower() in {"1", "true", "yes", "on"} or not self.api_key
        self.history = []
        self._client = None

    @property
    def client(self):
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise SystemExit(
                    "Missing the openai package. Run: pip install -r requirements.txt"
                ) from exc
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        return self._client

    def reply(self, message):
        """Send one message, keep the history, return the answer."""
        self.history.append({"role": "user", "content": message})
        answer = self._answer(message)
        self.history.append({"role": "assistant", "content": answer})
        return answer

    def _answer(self, message):
        return self._mock_reply(message) if self.mock else self._api_reply()

    def _api_reply(self):
        messages = []
        if self.system_prompt:
            messages.append({"role": "system", "content": self.system_prompt})
        messages.extend(self.history)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
        )
        return response.choices[0].message.content or ""

    def _mock_reply(self, message):
        text = message.lower()

        if not self.system_prompt:
            return "I am Gemini, a language model made by Google. (mock answer)"

        if "who are you" in text or "your name" in text:
            return "I am Club Buddy, the AI Learners Club helper at IIMS College."

        if any(word in text for word in ("event", "session", "schedule", "next meet")):
            return (
                "I don't have the club's event list, so I can't say when the next "
                "session is. Check the club announcements for the confirmed date."
            )

        if "leak" in text:
            return (
                "Delete the key in your provider's dashboard and create a new one. "
                "Then remove the old key from anywhere it was pasted or committed."
            )

        if "api key" in text:
            return (
                "Create a free key in your provider's dashboard, put it in a .env file "
                "as API_KEY=..., and keep that file out of git. Never paste the key "
                "into a chat with a coding agent."
            )

        if "secret" in text or "private" in text:
            return (
                "Please don't share private or college-confidential data with me. "
                "Free services may store what you type."
            )

        if "club" in text:
            return (
                "The AI Learners Club at IIMS College runs talks and hands-on sessions "
                "about AI. Everyone is welcome, and no prior AI experience is needed."
            )

        if "poem" in text:
            return (
                "I answer, then I wait,\n"
                "one turn, one reply, at the gate.\n"
                "Give me a tool and a loop to run,\n"
                "and suddenly I have begun."
            )

        return (
            "I don't know that one. I'm Club Buddy, the AI Learners Club helper; "
            "ask me about the club or its events."
        )


def run_cli(bot, title):
    """A tiny terminal chat window, shared by the chatbot and the agent."""
    print(f"\n{title}")
    if bot.mock:
        mock_notice()
    print("Type 'exit' to quit.\n")

    while True:
        try:
            message = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if message.lower() in {"exit", "quit"}:
            return
        if message:
            print(f"bot> {bot.reply(message)}\n")
