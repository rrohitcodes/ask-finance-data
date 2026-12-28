"""THE SCREEN. Run with: streamlit run app.py"""
import pandas as pd
import streamlit as st

import ai
from database import MAX_ROWS, Blocked, run_query

st.set_page_config(page_title="Ask your finance data")
st.title("Ask your finance data", anchor=False)
st.caption("Made-up costs, sales and budgets for 2023 and 2024, in Brazil, Europe, India and North America. Accuracy is not measured yet, so check each query.")

with st.form("ask", border=False):
    question = st.text_input("Your question", placeholder="Which region was most over budget in 2024?", max_chars=300)
    asked = st.form_submit_button("Ask", type="primary")

if asked and question.strip():
    try:
        with st.spinner("Writing the query"):
            reply = ai.write_query(question.strip())
    except ai.AIError as e:
        st.error(str(e))
        st.stop()

    if not reply.can_answer:
        st.subheader("I can't answer that one", anchor=False)
        st.text(reply.note)
        st.stop()

    st.markdown("**How your question was read**")
    st.text(reply.note)
    try:
        columns, rows, cut = run_query(reply.sql)
        if any(value is not None for row in rows for value in row):
            st.dataframe(pd.DataFrame(rows, columns=columns), hide_index=True)
            st.caption("Money is in thousand US dollars.")
        else:
            st.info("The query ran but found nothing. Try different words or dates.")
        if cut:
            st.warning(f"Only the first {MAX_ROWS} rows are shown.")
    except Blocked as e:
        st.error(str(e))
    st.markdown("**The query behind it**")
    st.caption(f"Written by {ai.MODELS[ai.PROVIDER]}.")
    st.code(reply.sql, language="sql", wrap_lines=True)
