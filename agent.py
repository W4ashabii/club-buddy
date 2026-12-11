"""Run Club Buddy as an agent: the same chatbot, plus tools and a loop.

    python agent.py

An agent is a chatbot that can act, look at the result, and decide the
next step. The only additions here are TOOLS and the loop in _agent_reply.
"""

import inspect
import json
import os
from datetime import datetime
from pathlib import Path

from bot import Chatbot, run_cli

MAX_STEPS_DEFAULT = 6
EVENTS_FILE = Path(__file__).with_name("events.json")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_club_events",
            "description": (
                "Return the AI Learners Club's upcoming events with their name, "
                "date, time and venue. Use this for any question about sessions."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Return the current local date and time on this computer.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


def get_club_events():
    events = json.loads(EVENTS_FILE.read_text(encoding="utf-8"))
    return sorted(events, key=lambda event: event.get("date", ""))


def get_current_time():
    now = datetime.now().astimezone()
    return {"now": now.isoformat(timespec="minutes"), "timezone": str(now.tzinfo)}


TOOL_FUNCTIONS = {
    "get_club_events": get_club_events,
    "get_current_time": get_current_time,
}


def preview(value, limit=300):
    """A short, readable view of a tool result for the terminal."""
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else f"{text[:limit]} ..."


def parse_arguments(raw):
    """Tool arguments should be a JSON object. Weak models sometimes send junk."""
    try:
        arguments = json.loads(raw or "{}")
    except json.JSONDecodeError:
        return {}
    return arguments if isinstance(arguments, dict) else {}


def run_tool(name, arguments):
    """Look up a tool and call it with only the arguments it accepts."""
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return {"error": f"unknown tool: {name}"}

    accepted = inspect.signature(function).parameters
    kwargs = {key: value for key, value in arguments.items() if key in accepted}
    try:
        return function(**kwargs)
    except (TypeError, ValueError, OSError) as exc:
        return {"error": str(exc)}


class Agent(Chatbot):
    """Chatbot + tools + a loop. Same persona, same history, one new ability."""

    def _answer(self, message):
        return self._mock_agent_reply(message) if self.mock else self._agent_reply()

    def _agent_reply(self):
        max_steps = int(os.getenv("MAX_STEPS", MAX_STEPS_DEFAULT))
        messages = []
        if self.system_prompt:
            messages.append({"role": "system", "content": self.system_prompt})
        messages.extend(self.history)

        for step in range(1, max_steps + 1):
            response = self._create(
                model=self.model,
                messages=messages,
                tools=TOOLS,
            )
            choice = response.choices[0].message

            if not choice.tool_calls:
                return choice.content or ""

            # The model asked for a tool. Show the step, run it, feed back the result.
            messages.append(
                {
                    "role": "assistant",
                    "content": choice.content,
                    "tool_calls": [call.model_dump() for call in choice.tool_calls],
                }
            )
            for call in choice.tool_calls:
                name = call.function.name
                arguments = parse_arguments(call.function.arguments)
                result = run_tool(name, arguments)
                print(f"[step {step}] tool:   {name}({json.dumps(arguments)})")
                print(f"[step {step}] result: {preview(result)}")
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(result),
                    }
                )

        return "I stopped after too many steps. Try a simpler question."

    def _mock_agent_reply(self, message):
        text = message.lower()

        if any(word in text for word in ("event", "session", "schedule", "next meet")):
            print("[step 1] tool:   get_club_events({})")
            events = get_club_events()
            print(f"[step 1] result: {preview(events)}")
            next_event = events[0]
            return (
                f"The next session is {next_event['name']} on {next_event['date']} "
                f"at {next_event['time']}, in {next_event['venue']}."
            )

        if any(word in text for word in ("time", "date", "today")):
            print("[step 1] tool:   get_current_time({})")
            now = get_current_time()
            print(f"[step 1] result: {json.dumps(now, ensure_ascii=False)}")
            return f"It is {now['now']} on this computer ({now['timezone']})."

        return super()._mock_reply(message)


def main():
    run_cli(Agent(), "Club Buddy, now with tools and a loop (an agent).")


if __name__ == "__main__":
    main()
