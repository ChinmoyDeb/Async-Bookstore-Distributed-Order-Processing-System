import sqlite3
import json

DB_NAME = "bookstore_orders.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

print("\nOrders\n")

cursor.execute("SELECT * FROM orders")

rows = cursor.fetchall()

for row in rows:

    order_id,user,address,items,time = row

    items = json.loads(items)

    print(order_id,user,address,items,time)

print("\nInventory\n")

cursor.execute("SELECT * FROM inventory")

rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()