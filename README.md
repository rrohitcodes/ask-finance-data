# Ask your finance data: the simple version

Type a finance question in plain English. an AI model writes a read-only query, the app runs it, and you see the table and the query behind it. The company and its numbers are made up.

## Run it

You need Python 3.11 or newer.

**1. Get a free Gemini key.** Create one in [Google AI Studio](https://aistudio.google.com/apikey). Never put it in the code, in GitHub or in a chat.

**2. Open a terminal inside this folder and install the app.** You do this once.

Mac:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows (PowerShell):

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**3. Give it your key and start it.** The first line waits for you to paste the key and press Enter. The key lasts until you close the terminal, so repeat this step next time.

Mac (nothing appears as you paste):

```
read -rs GEMINI_API_KEY && export GEMINI_API_KEY
.venv/bin/python -m streamlit run app.py
```

Windows (PowerShell):

```
$env:GEMINI_API_KEY = Read-Host "Paste your Gemini key"
.venv\Scripts\python -m streamlit run app.py
```

## Good to know about free Gemini

- Google may use what you type to improve its products, and people may read it. Use only made-up data, and tell your testers.
- The free tier has limits per minute and per day. Yours are in [AI Studio](https://aistudio.google.com/rate-limit).
- Google's terms require the paid tier if you offer the app to users in the European Economic Area, Switzerland or the UK.

## Switch to Claude

In `ai.py`, change `PROVIDER = "gemini"` to `PROVIDER = "claude"`, then restart the app. The model names are on the next line.

This needs a Claude Console account, which is separate from a claude.ai subscription and is billed for what you use. Set a spending limit there first, because this app has none. Connect it once:

```
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

The Claude model, Opus 5.6, needs your account to allow 30-day data retention. If it declines a question by mistake, Claude may answer with another model. To turn that off, remove `fallbacks="default"` in `ai.py`.

## Three questions to try

1. "Which region was most over budget in 2024?" The right answer is Europe, by $1,600.0 thousand.
2. "Why were freight costs over budget in Brazil in Q3 2024?" They were not: actual was $1,303.8 thousand against a budget of $1,306.7 thousand.
3. "What is the salary of the head of marketing?" It should say it can't answer.

## How it works

| File | What it does |
| --- | --- |
| `app.py` | The screen |
| `ai.py` | The prompt, the switch, and the only calls to an AI |
| `database.py` | Loads the data, and refuses any query that does more than read it |
| `data/` | The made-up data, and the dictionary the AI reads |
| `tests/` | Code tests, which never call an AI |

The AI sees the dictionary and your question. It never sees the rows, so it cannot invent a number. It can still write the wrong query, which is why the query is always shown.

## Check the code

```
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

On Windows, use `.venv\Scripts\python` in place of `.venv/bin/python`.
