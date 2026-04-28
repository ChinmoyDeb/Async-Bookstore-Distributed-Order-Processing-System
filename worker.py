import os
import boto3
import json
import time
import sqlite3
from botocore.exceptions import ClientError

SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")

DB_NAME = "bookstore_orders.db"
LOW_STOCK_THRESHOLD = 5

sqs_client = boto3.client("sqs")
sns_client = boto3.client("sns")


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        shipping_address TEXT,
        items_json TEXT,
        processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        item_id TEXT PRIMARY KEY,
        stock_level INTEGER
    )
    """)

    cursor.execute("SELECT COUNT(*) FROM inventory")
    if cursor.fetchone()[0] == 0:

        default_stock = [
            ("book_987",6),
            ("book_123",6),
            ("book_456",6),
            ("book_789",7),
            ("book_010",8),
            ("book_112",6),
            ("book_314",6),
            ("book_592",6),
            ("book_653",6)
        ]

        cursor.executemany(
            "INSERT INTO inventory VALUES (?,?)",
            default_stock
        )

    conn.commit()
    conn.close()


def save_order(order):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    items_json = json.dumps(order["items"])

    cursor.execute("""
    INSERT INTO orders (user_id,shipping_address,items_json)
    VALUES (?,?,?)
    """,(order["user_id"],order["shipping_address"],items_json))

    conn.commit()
    conn.close()


def check_inventory(item_id,quantity):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT stock_level FROM inventory WHERE item_id=?",
        (item_id,)
    )

    result = cursor.fetchone()

    if not result:
        conn.close()
        return False,0

    stock = result[0]

    if stock < quantity:
        conn.close()
        return False,stock

    new_stock = stock - quantity

    cursor.execute(
        "UPDATE inventory SET stock_level=? WHERE item_id=?",
        (new_stock,item_id)
    )

    conn.commit()
    conn.close()

    return True,new_stock


def send_low_stock_alert(item_id,stock):

    if not SNS_TOPIC_ARN:
        return

    message = f"Low stock warning for {item_id}. Remaining stock: {stock}"

    try:
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Message=message,
            Subject="Low Inventory Alert"
        )
    except ClientError:
        pass


def process_order(order):

    item = order["items"][0]

    item_id = item["item_id"]
    quantity = item["quantity"]

    success,new_stock = check_inventory(item_id,quantity)

    if not success:
        raise Exception("Out of stock")

    time.sleep(2)

    save_order(order)

    if new_stock <= LOW_STOCK_THRESHOLD:
        send_low_stock_alert(item_id,new_stock)


init_db()

print("Worker started")

while True:

    try:

        response = sqs_client.receive_message(
            QueueUrl=SQS_QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=10
        )

        if "Messages" not in response:
            print("Waiting for messages")
            continue

        message = response["Messages"][0]

        receipt = message["ReceiptHandle"]

        body = json.loads(message["Body"])

        try:

            process_order(body)

            sqs_client.delete_message(
                QueueUrl=SQS_QUEUE_URL,
                ReceiptHandle=receipt
            )

            print("Order processed")

        except Exception as e:

            print("Order failed",e)

            sqs_client.delete_message(
                QueueUrl=SQS_QUEUE_URL,
                ReceiptHandle=receipt
            )

    except ClientError:

        time.sleep(10)