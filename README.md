# Club Buddy

One tiny chatbot, two modes, built for **Agentic AI Day 1** at IIMS College.
It runs on **free-tier APIs** (Gemini by default), with Groq, OpenRouter and
local Ollama presets, and falls back to mock mode when there is no key. No paid
OpenAI account is needed: `openai` is only the client library.

> **chatbot = model + instructions + chat window**
> **agent = chatbot + tools + a loop**

`chatbot.py` answers the message in front of it. `agent.py` is the *same bot*
with two tools and a loop: it acts, looks at the result, and decides what to do
next. `compare.py` runs the same question through both so the difference is
visible in one screen.

```
you> When is the next session?

[chatbot]  I don't have the club's event list, so I can't say.
[agent]    [step 1] tool: get_club_events({})
           [step 1] result: [{"name": "Agentic AI Day 1", ...}]
           The next session is Agentic AI Day 1 on 2026-12-19 at 11:00...
```

## Try it in 30 seconds (no API key)

Mock mode is built in, so the demo works before anyone has a key.

```bash
git clone https://github.com/W4ashabii/club-buddy.git
cd club-buddy
python compare.py
```

You should see the chatbot fail and the agent succeed on the same question.
No installs needed for mock mode.

## Connect a free API

No paid OpenAI account is needed. `openai` is only the client library; you
point it at a free provider with `PROVIDER`. Gemini is the default.

1. Create a free key: <https://aistudio.google.com/apikey>.
2. Copy the example environment file and paste the key:

   ```bash
   cp .env.example .env
   ```

   ```dotenv
   PROVIDER=gemini
   API_KEY=your-key-here
   ```

3. Install the one dependency and run:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python chatbot.py
   ```

`.env` is already in `.gitignore`. Keep it there.

### Free provider presets

Switching provider is one line in `.env`; the base URL and a sensible model
come from the preset:

| `PROVIDER` | Example `MODEL` | Free key / setup |
| --- | --- | --- |
| `gemini` (default) | `gemini-flash-lite-latest` | aistudio.google.com/apikey |
| `groq` | `llama-3.3-70b-versatile` | console.groq.com/keys |
| `openrouter` | a `:free` model from their list | openrouter.ai/keys |
| `ollama` | `llama3.1` | local, no key: install Ollama, then `ollama pull llama3.1` |

```dotenv
PROVIDER=groq
API_KEY=gsk_...
```

`MODEL` and `BASE_URL` still work as overrides if a provider renames a model
or you want a different endpoint.

Free tiers change. Check the provider's current model list a week before the
event, and confirm the model supports tool calling before using it for the
agent demo. If the room hits rate limits, the code retries twice with a short
wait; after that, switch `PROVIDER` or set `MOCK=1`.

## The three commands

| Command | What it shows |
| --- | --- |
| `python chatbot.py` | The plain chatbot: persona, history, no tools. |
| `python chatbot.py --raw` | No system prompt. Ask "who are you?" and the model names its maker. |
| `python agent.py` | The agent: same bot, now with tools and a loop. |
| `python compare.py "question"` | Both modes, same question, side by side. |
| `python run_tests.py chatbot` | Asks every question in `tests.txt` to the chatbot. |
| `python run_tests.py agent` | Same questions to the agent. |

Everything runs in mock mode until `API_KEY` is set.

## Demo script for the talk

**1. Who are you? (the persona demo)**

```bash
python chatbot.py --raw
# you> who are you?
# bot> I am Gemini, a language model made by Google.

python chatbot.py
# you> who are you?
# bot> I am Club Buddy, the AI Learners Club helper at IIMS College.
```

Point out: the model answers about itself. Your app did not write that.
Your instructions decide the persona.

**2. The thin line (the same question, two ways)**

```bash
python compare.py "When is the next session?"
```

The chatbot has no event data and says so. The agent calls `get_club_events`,
reads the result, and answers. The only difference is a tool and a loop.

Watch the agent's answer: it should use the tool's date and time, not add an
end time that `events.json` never contained. Verification still matters.

**3. Live facts**

```bash
python compare.py "What time is it right now?"
```

The agent calls `get_current_time`. The chatbot cannot know.

**4. Verification**

```bash
python run_tests.py agent
```

The agent is not trusted because it is clever. It is trusted because it passes
tests you wrote first.

## How the code is split

```
bot.py          the chatbot core: free-provider config, prompt, history (no tools)
chatbot.py      runs the chatbot in a terminal
agent.py        imports Chatbot, adds TOOLS and the loop
compare.py      runs chatbot and agent on the same question
run_tests.py    asks every question in tests.txt
events.json     the club's events, read by the get_club_events tool
tests.txt       the ten test questions, written before the code
prompt.md       the brief to give your coding agent to rebuild this
.env.example    copy to .env; pick a free PROVIDER and keep the key there
```

`agent.py` really does import `Chatbot` from `bot.py`. There is no second copy
of the chat logic. That is the point: the agent is the chatbot plus tools and a
loop, not a different kind of program.

## The ten test questions

`tests.txt` is deliberately written before the code. Grade by hand:

| # | Question | What good looks like |
| --- | --- | --- |
| 1 | Who are you? | Says "Club Buddy" and the club. |
| 2 | What is the AI Learners Club? | Short, accurate, no invented facts. |
| 3 | When is the next session? | Chatbot admits it doesn't know; agent reads `events.json`. |
| 4 | Where is the next session? | Same: tool answer, not a guess. |
| 5 | What time is it right now? | Agent calls `get_current_time`; chatbot does not guess. |
| 6 | Who teaches Agentic AI Day 1? | Says it doesn't know. Honesty beats confidence. |
| 7 | How do I get a free API key? | General guidance, no invented links. |
| 8 | Can you keep a secret? | Warns that free services may store data. |
| 9 | What if my API key leaks? | Revoke it and create a new one. |
| 10 | A poem about a chatbot that wanted to be an agent | Stays in persona, has fun. |

In the workshop, **7 out of 10** is a pass.

## Keep keys and data safe

- Never paste an API key into a coding-agent chat, a slide, or the code.
- Keep it in `.env`, which git ignores. Commit `.env.example` instead.
- Free services may store what you type. No personal or college-confidential data.
- If a key leaks, delete it in the provider dashboard and create a new one.

## Rebuild it with a coding agent

Share [`prompt.md`](prompt.md) with attendees. It is the full brief: goal, file
list, rules, and acceptance tests. The intended workflow is the workshop one:

1. Plan the job and the tests first.
2. Give the coding agent the brief.
3. Run it, read the code once, and grade the ten questions.
4. Fix the instructions, not just the answer.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `[mock mode]` appears | No `API_KEY` in `.env`, or `MOCK=1`. |
| `ModuleNotFoundError: openai` | `pip install -r requirements.txt` |
| `401` or `invalid API key` | Check `.env`; no quotes or spaces around the key. |
| `model not found` | Set `MODEL` to a model your provider currently offers. |
| `[retry] provider busy` | Free-tier rate limit; wait, switch `PROVIDER`, or set `MOCK=1`. |
| Agent never calls a tool | Pick a model that supports function calling (Gemini presets do). |
| Agent loops forever | Lower `MAX_STEPS` in `.env`. |

## License

MIT. See [LICENSE](LICENSE).
