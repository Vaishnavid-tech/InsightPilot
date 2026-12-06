import pandas as pd

orders = pd.read_csv("data/raw/olist_orders_dataset.csv")

# keep only rows where the delivery date is blank
missing = orders[orders["order_delivered_customer_date"].isnull()]

print("All orders:")
print(orders["order_status"].value_counts())

print("\nOrders with no delivery date:")
print(missing["order_status"].value_counts())