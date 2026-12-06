import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SCHEMA = """
MySQL database insightpilot. Tables and columns:
orders(order_id, customer_id, order_status, order_purchase_timestamp,
       order_delivered_customer_date, order_estimated_delivery_date)
order_items(order_id, order_item_id, product_id, seller_id, price, freight_value)
customers(customer_id, customer_unique_id, customer_city, customer_state)
products(product_id, product_category_name)
product_category_name_translation(product_category_name, product_category_name_english)
order_reviews(order_id, review_score)
Rules:
- Revenue means SUM(order_items.price) for orders with order_status = 'delivered'.
- Join orders to order_items on order_id, orders to customers on customer_id.
- Round money values to 2 decimals with ROUND().
- A delivered order is Late when DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date); otherwise On time.
- Only include orders with order_status = 'delivered' and a non-null order_delivered_customer_date when analysing delivery.
- Join order_reviews to orders on order_id for review scores.
- Write one MySQL SELECT query only. Return only the SQL, nothing else.
"""

def question_to_sql(question):
    prompt = SCHEMA + "\nQuestion: " + question
    reply = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL"), contents=prompt
    )
    sql = reply.text.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql

FORBIDDEN = ["insert", "update", "delete", "drop", "alter",
             "truncate", "create", "grant", "replace", ";"]

def is_safe(sql):
    s = sql.strip().rstrip(";").lower()
    if not s.startswith("select"):
        return False
    return not any(word in s for word in FORBIDDEN)

if __name__ == "__main__":
    sql = question_to_sql("Which 5 states have the highest revenue?")
    print(sql)
    print("Safe to run:", is_safe(sql))
    print("Test bad SQL:", is_safe("DROP TABLE orders"))