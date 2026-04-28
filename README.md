\# Async Bookstore – Distributed Order Processing System



A cloud-inspired asynchronous order processing system built using \*\*FastAPI\*\*, \*\*AWS SQS\*\*, and \*\*Python workers\*\*.



This project demonstrates a \*\*producer–consumer architecture\*\* where customer orders are queued and processed asynchronously by background workers.



\---



\## Architecture



Frontend → FastAPI API → AWS SQS Queue → Worker → SQLite Database → AWS SNS Alert



\---



\## Features



\- Asynchronous order processing

\- Queue-based architecture using AWS SQS

\- Background worker for order processing

\- Inventory management system

\- Low stock alerts using AWS SNS

\- Simple frontend bookstore UI



\---



\## Technologies



Python  

FastAPI  

AWS SQS  

AWS SNS  

SQLite  

HTML / JavaScript  



\---



\## Project Structure



async-bookstore



│  

├── main.py          # FastAPI backend (producer)  

├── worker.py        # Background worker (consumer)  

├── view\_db.py       # Utility script to inspect database  

├── index.html       # Frontend UI  

├── requirements.txt # Python dependencies  

├── README.md  

└── .gitignore  



\---



\## Running the Project



\### 1 Install dependencies



pip install -r requirements.txt



\---



\### 2 Configure AWS Environment Variables



You must configure the following variables before running:



SQS\_QUEUE\_URL  

SNS\_TOPIC\_ARN  



Example (Linux / macOS)



export SQS\_QUEUE\_URL="your-sqs-url"  

export SNS\_TOPIC\_ARN="your-sns-arn"  



Example (Windows PowerShell)



$env:SQS\_QUEUE\_URL="your-sqs-url"  

$env:SNS\_TOPIC\_ARN="your-sns-arn"  



\---



\### 3 Start the FastAPI backend



uvicorn main:app --reload



API will start at



http://127.0.0.1:8000



\---



\### 4 Start the worker



python worker.py



The worker continuously polls the queue and processes incoming orders.



\---



\### 5 Open the frontend



Open the following file in your browser



index.html



You can now place orders through the UI.



\---



\## Database



The system uses SQLite to store:



\- Orders

\- Inventory levels



You can inspect the database using:



python view\_db.py



\---



\## Notes



\- AWS credentials must be configured locally.

\- This project demonstrates asynchronous distributed system architecture.

\- For production systems you would normally use PostgreSQL, Docker, and cloud deployment.



\---



\## Author



Async Bookstore – demonstration project for asynchronous backend architecture using Python and AWS services.

