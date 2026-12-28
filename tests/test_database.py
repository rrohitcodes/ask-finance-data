import pytest

from database import MAX_ROWS, Blocked, run_query


@pytest.mark.parametrize("sql", [
    "DELETE FROM costs", "SELECT 1; DROP TABLE costs", "WITH x AS (SELECT 1) DELETE FROM costs", "PRAGMA table_info(costs)",
    "SELECT * FROM salaries", "SELECT * FROM sqlite_master", "SELECT load_extension('x')", "SELECT randomblob(999999999)",
    "SELECT printf('%999999999d', 1)", "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT SUM(i) FROM n",
    "SELECT COUNT(*) FROM costs a JOIN costs b JOIN costs c JOIN costs d", "",
])
def test_unsafe_queries_are_stopped(sql):
    with pytest.raises(Blocked):
        run_query(sql)


def test_a_known_answer():
    _, rows, _ = run_query("SELECT region, ROUND(SUM(actual) - SUM(budget), 1) AS gap FROM costs WHERE month LIKE '2024%' GROUP BY region ORDER BY gap DESC")
    assert rows[0] == ("Europe", 1600.0)


def test_long_results_are_cut():
    _, rows, cut = run_query("SELECT * FROM costs")
    assert len(rows) == MAX_ROWS and cut
