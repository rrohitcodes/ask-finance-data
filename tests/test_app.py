"""Uses the screen with a pretend AI. No key, no cost."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import ai

APP = str(Path(__file__).parent.parent / "app.py")


def ask(monkeypatch, reply):
    def pretend(question):
        if isinstance(reply, Exception):
            raise reply
        return ai.Reply(**reply)
    monkeypatch.setattr(ai, "write_query", pretend)
    app = AppTest.from_file(APP, default_timeout=20).run()
    app.text_input[0].set_value("A question")
    app.button[0].click().run()
    assert not app.exception
    return app


def test_shows_the_table_and_the_query(monkeypatch):
    sql = "SELECT region, SUM(actual) AS actual FROM costs GROUP BY region"
    app = ask(monkeypatch, dict(can_answer=True, sql=sql, note="Total costs by region."))
    assert len(app.dataframe[0].value) == 4 and app.code[0].value == sql


@pytest.mark.parametrize("sql", ["DELETE FROM costs", "SELECT nothing FROM costs"])
def test_a_bad_query_shows_an_error_and_the_query(monkeypatch, sql):
    app = ask(monkeypatch, dict(can_answer=True, sql=sql, note="n"))
    assert app.error and not app.dataframe and app.code[0].value == sql


def test_an_empty_result_says_so(monkeypatch):
    app = ask(monkeypatch, dict(can_answer=True, sql="SELECT SUM(actual) FROM costs WHERE region = 'Mars'", note="n"))
    assert "found nothing" in app.info[0].value


def test_says_when_it_cannot_answer(monkeypatch):
    app = ask(monkeypatch, dict(can_answer=False, sql="", note="There is no salary data."))
    assert "can't answer" in app.subheader[0].value and not app.code


def test_an_ai_problem_is_shown_plainly(monkeypatch):
    assert ask(monkeypatch, ai.AIError("Not signed in to Claude.")).error[0].value == "Not signed in to Claude."
