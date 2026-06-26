import os

from dotenv import load_dotenv


load_dotenv()

RABBITMQ_URL = os.environ["RABBITMQ_URL"]
NAME = "vromanovskii"
ORDER_PORTFOLIO = "M01+00000000"
ORDER_CLIENT_CODE = "MIPT"
STATUS_ROUTING_KEY = "sandbox.status"
ORDERS_EXCHANGE = "sandbox.orders"
STATUS_EXCHANGE = "sandbox.order.status"
TRADES_EXCHANGE = "sandbox.trades"
TICKS_EXCHANGE = "marketdata.ticks.alor"
ORDERBOOKS_EXCHANGE = "marketdata.orderbooks.alor"
QUEUE_ARGUMENTS = {
    "x-max-length": 1000,
    "x-overflow": "drop-head",
}
