from getpass import getpass
import pymysql

pw = getpass("insightpilot_ro password: ")
try:
    conn = pymysql.connect(host="localhost", user="insightpilot_ro",
                           password=pw, database="insightpilot")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM orders")
    print("Login OK. Orders:", cur.fetchone()[0])
except Exception as e:
    print("Login failed:", e)