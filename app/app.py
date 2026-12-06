import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from ai_sql import question_to_sql, is_safe

st.set_page_config(page_title="InsightPilot", layout="wide")
st.title("InsightPilot")
st.caption("Delivered orders, Jan 2017 - Aug 2018, amounts in R$")

password = st.text_input("MySQL password", type="password")

if password:
    url = URL.create(
        "mysql+pymysql", username="insightpilot_ro", password=password,        host="localhost", port=3306, database="insightpilot",
    )
    engine = create_engine(url)

    def run(query):
        return pd.read_sql(text(query), engine)

    totals = run("""
        SELECT ROUND(SUM(i.price), 2) AS revenue,
               COUNT(DISTINCT o.order_id) AS orders
        FROM orders AS o
        JOIN order_items AS i ON o.order_id = i.order_id
        WHERE o.order_status = 'delivered'
    """)
    col1, col2 = st.columns(2)
    col1.metric("Total Revenue (R$)", f"{totals['revenue'][0]:,.2f}")
    col2.metric("Delivered Orders", f"{totals['orders'][0]:,}")

    monthly = run("""
        SELECT DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
               ROUND(SUM(i.price), 2) AS revenue
        FROM orders AS o
        JOIN order_items AS i ON o.order_id = i.order_id
        WHERE o.order_status = 'delivered'
          AND o.order_purchase_timestamp >= '2017-01-01'
          AND o.order_purchase_timestamp < '2018-09-01'
        GROUP BY month
        ORDER BY month
    """)
    st.subheader("Monthly Revenue")
    st.line_chart(monthly, x="month", y="revenue")

    st.divider()
    st.subheader("Ask a question about the sales data")
    question = st.text_input("Example: Which 5 states have the highest revenue?")

    if st.button("Ask") and question:
        try:
            sql = question_to_sql(question)
            st.code(sql, language="sql")
            if is_safe(sql):
                result = run(sql).round(2)
                st.dataframe(result, use_container_width=True)
            else:
                st.error("Blocked: only read-only SELECT queries are allowed.")
        except Exception as e:
            st.error(f"Something went wrong: {e}")