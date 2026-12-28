# Ask your finance data: the simple version

Type a finance question in plain English. Claude writes a read-only query, the app runs it, and you see the table and the query behind it. The company and its numbers are made up.

## Run it

You need Python 3.11 or newer. In a terminal, inside this folder:

```
python3 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Connect it to Claude once. This needs a Claude Console account, which is separate from a claude.ai subscription and is billed for what you use. Set a spending limit in the Console first, because this version has no limit of its own.

```
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

Then start it:

```
streamlit run app.py
```

Never put a key in the code or in a file that goes to GitHub.

The model, Opus 5.6, needs your Console account to allow 30-day data retention. If it declines a question by mistake, Claude may answer with another model. To turn that off, remove the line with `fallbacks` in `ai.py`.

## Three questions to try

1. "Which region was most over budget in 2024?" The right answer is Europe, by $1,600.0 thousand.
2. "Why were freight costs over budget in Brazil in Q3 2024?" They were not: actual was $1,303.8 thousand against a budget of $1,306.7 thousand.
3. "What is the salary of the head of marketing?" It should say it can't answer.

## How it works

| File | What it does |
| --- | --- |
| `app.py` | The screen |
| `ai.py` | The prompt, and the only call to Claude |
| `database.py` | Loads the data, and refuses any query that does more than read it |
| `data/` | The made-up data, and the dictionary Claude reads |
| `tests/` | Code tests, which never call Claude |

Claude sees the dictionary and your question. It never sees the rows, so it cannot invent a number. It can still write the wrong query, which is why the query is always shown.

## Check the code

```
pip install -r requirements-dev.txt
python -m pytest -q
```
