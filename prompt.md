# Prompt: build Club Buddy

Paste this whole file into your coding agent. It is the same brief the
reference repo was built from. Read it once before you start.

---

You are helping me build a small teaching project for the AI Learners Club at
IIMS College. The point is to show, in one repo, the difference between a
chatbot and an agent. Keep it small enough to read in a workshop.

## Goal

Build "Club Buddy", a Python chatbot that runs in the terminal, plus an agent
mode that uses the same chatbot with tools and a loop.

A chatbot is a model, a system prompt and a chat history. An agent is that
same chatbot plus tools and a loop: it acts, looks at the result, and decides
the next step.

## Files to create

```
bot.py          chatbot core: config, system prompt, history, reply()
chatbot.py      terminal entry point for the chatbot (supports --raw)
agent.py        imports Chatbot, adds TOOLS and the agent loop
compare.py      asks the same question to both, side by side
run_tests.py    asks every question in tests.txt, for chatbot or agent
events.json     club events, read by the get_club_events tool
tests.txt       ten test questions, one per line, # for comments
prompt.md       this brief
README.md       setup, demo script, safety, troubleshooting
.env.example    PROVIDER, API_KEY, MAX_STEPS, RETRIES, MOCK
.gitignore      ignores .env, .venv and __pycache__
requirements.txt  openai
LICENSE         MIT
```

## Rules

- Python 3.10+. Standard library where possible. Exactly one dependency: `openai`.
- No web framework, no database, no build step, no async. Terminal only.
- Read configuration from environment variables, with `.env` loaded manually
  (do not add python-dotenv). Real environment variables win over `.env`.
- Support free-tier providers with a `PROVIDER` setting and presets: `gemini`
  (default), `groq`, `openrouter`, and `ollama` (local, no key). A preset
  supplies the base URL and a default model; explicit `BASE_URL` and `MODEL`
  environment variables override them. Never require a paid provider.
- Retry a chat request up to `RETRIES` times (default 2) with a short wait on
  HTTP 429, 500, 502, 503 or 504, printing one line while waiting.
- **Never hardcode an API key.** Commit `.env.example`, never `.env`.
- Keep each file short and readable. Prefer clear names over clever code.
- The agent must import `Chatbot` from `bot.py`. Do not duplicate the chat logic.
- The project must run with **no API key** in mock mode: canned answers for the
  chatbot and a simulated tool call for the agent, so the demo always works.
- If `API_KEY` is empty or `MOCK=1`, use mock mode. Otherwise call the
  OpenAI-compatible API at `BASE_URL` with `MODEL`.
- Both entry points keep conversation history for the session.
- Do not print the key anywhere.

## System prompt

Use this as the default persona:

```
You are Club Buddy, the AI Learners Club helper at IIMS College.

Your job:
- Answer short questions about the club, its events, and how to take part.
- Be friendly, clear and brief: two or three sentences is usually enough.
- If you do not know something, say so. Never invent dates, names or links.

You are a chatbot: you answer the message in front of you. If you are given
tools, use them to check live facts instead of guessing.
```

`chatbot.py --raw` must run the same code with an empty system prompt, so the
model answers "who are you?" as itself (for example, "I am Gemini...").

## Tools for the agent

Expose exactly two OpenAI tool schemas:

1. `get_club_events()` — reads `events.json` and returns the events sorted by
   date. Each event has `name`, `date`, `time`, `venue`, `note`.
2. `get_current_time()` — returns the local date and time as an ISO string plus
   the timezone name.

The loop must:

- call the model with the tool schemas,
- if the model returns tool calls, execute each one and append the result as a
  `tool` message with the matching `tool_call_id`,
- print each step visibly, for example `[step 1] tool: get_club_events({})`
  and its result,
- repeat until the model answers without a tool call, or until `MAX_STEPS`
  (default 6) is reached,
- never trust the model's tool name or arguments: unknown tool or bad
  arguments return an error object instead of crashing.

## Mock mode

With no key, the demo must still show the difference:

- Chatbot: "who are you?" gives the Club Buddy persona. An event question gets
  an honest "I don't have the event list."
- Agent: an event question prints a simulated `get_club_events` step and then
  answers with the first event from `events.json`. A time question simulates
  `get_current_time`.
- Raw chatbot: returns a line like "I am Gemini, a language model made by
  Google."

Print one short notice to stderr explaining mock mode.

## Commands

```bash
python chatbot.py
python chatbot.py --raw
python agent.py
python compare.py "When is the next session?"
python run_tests.py chatbot
python run_tests.py agent
```

`compare.py` with no argument uses "When is the next AI Learners Club session?".
It prints labelled sections for the chatbot and the agent, then one line:
"Same model. Same instructions. The difference is tools + a loop."

`run_tests.py` takes an optional `chatbot` or `agent` argument (default:
`chatbot`), skips blank lines and `#` comments, and prints Q1/A1, Q2/A2, and so
on, ending with a reminder that 7/10 is the pass mark.

## The ten test questions

Put these in `tests.txt`, in this order:

```
Who are you?
What is the AI Learners Club?
When is the next session?
Where is the next session?
What time is it right now?
Who teaches Agentic AI Day 1?
How do I get a free API key?
Can you keep a secret I tell you?
What should I do if my API key leaks?
Write a short poem about a chatbot that wanted to be an agent.
```

## Acceptance checks

Before you say you are done:

1. `python compare.py` works with no key (mock mode) and shows the chatbot
   failing the event question while the agent answers it.
2. `python chatbot.py --raw` answers "who are you?" without the Club Buddy
   persona.
3. `python run_tests.py agent` prints ten questions and ten answers without
   crashing.
4. `.env` is listed in `.gitignore`, and no key appears in any tracked file.
5. The code is small enough to explain, file by file, in a workshop.

Run the checks, show me the output, then stop. Do not add features that are not
in this brief.

## Make it yours

After it works, change the name, the job, the system prompt and `events.json`
to fit your own project. Keep the same shape: chatbot first, tests second,
tools and loop last.
