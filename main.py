import os
import boto3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from botocore.exceptions import ClientError
from fastapi.middleware.cors import CORSMiddleware

# Load AWS configuration from environment variables
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL")

class Order(BaseModel):
    user_id: str
    items: list[dict]
    shipping_address: str

app = FastAPI()

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sqs_client = boto3.client("sqs")

@app.post("/place-order")
async def place_order(order: Order):

    if not SQS_QUEUE_URL:
        raise HTTPException(
            status_code=500,
            detail="SQS_QUEUE_URL not configured"
        )

    try:
        message_body = order.model_dump_json()

        response = sqs_client.send_message(
            QueueUrl=SQS_QUEUE_URL,
            MessageBody=message_body
        )

        return {
            "status": "Order Received",
            "message": "Order queued for processing"
        }

    except ClientError:
        raise HTTPException(
            status_code=500,
            detail="Failed to send message to queue"
        )

@app.get("/")
def read_root():
    return {"message": "Async Bookstore API running"}