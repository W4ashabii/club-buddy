"""Run Club Buddy as a plain chatbot: no tools, no loop.

    python chatbot.py          # with the Club Buddy system prompt
    python chatbot.py --raw    # no system prompt: ask the model who it is
"""

import sys

from bot import SYSTEM_PROMPT, Chatbot, run_cli


def main():
    raw = "--raw" in sys.argv
    bot = Chatbot(system_prompt="" if raw else SYSTEM_PROMPT)
    title = "Club Buddy, the plain chatbot."
    if raw:
        title += " (raw mode: no system prompt)"
    run_cli(bot, title)


if __name__ == "__main__":
    main()
