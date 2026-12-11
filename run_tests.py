"""Ask every question in tests.txt and print the answers.

    python run_tests.py chatbot
    python run_tests.py agent

Grade the answers by hand. In the workshop, 7 out of 10 is a pass.
"""

import sys
from pathlib import Path

from agent import Agent
from bot import Chatbot, mock_notice

TESTS_FILE = Path(__file__).with_name("tests.txt")


def main():
    target = (sys.argv[1] if len(sys.argv) > 1 else "chatbot").lower()
    if target not in {"chatbot", "agent"}:
        raise SystemExit("Usage: python run_tests.py [chatbot|agent]")

    questions = [
        line.strip()
        for line in TESTS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    bot = Agent() if target == "agent" else Chatbot()

    print(f"Testing the {target} with {len(questions)} questions.\n")
    if bot.mock:
        mock_notice(bot.provider)
    for number, question in enumerate(questions, start=1):
        print(f"Q{number}. {question}")
        print(f"A{number}. {bot.reply(question)}\n")

    print(f"Answered {len(questions)} questions. Grade them by hand: 7/10 is the pass mark.")


if __name__ == "__main__":
    main()
