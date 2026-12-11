"""Ask the same question to the chatbot and the agent, side by side.

    python compare.py
    python compare.py "When is the next session?"

Same model, same system prompt, same history code. The only difference
is that the agent can call tools and loop.
"""

import sys

from agent import Agent
from bot import Chatbot, mock_notice

DEFAULT_QUESTION = "When is the next AI Learners Club session?"


def main():
    question = " ".join(sys.argv[1:]).strip() or DEFAULT_QUESTION

    print("=" * 62)
    print(f"QUESTION: {question}")
    print("=" * 62)

    chatbot = Chatbot()
    if chatbot.mock:
        print()
        mock_notice(chatbot.provider)

    print("\n[chatbot] no tools, one answer\n")
    print(chatbot.reply(question))

    print("\n[agent] tools + a loop\n")
    print(Agent().reply(question))
    print()

    print("=" * 62)
    print("Same model. Same instructions. The difference is tools + a loop.")
    print("=" * 62)


if __name__ == "__main__":
    main()
