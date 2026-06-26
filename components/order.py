from components import config
import json
import aio_pika
from datetime import datetime


def generate_strategy_id(args):
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{config.NAME}_{args.ticker}_{now}"

async def place_order(channel, args, price, qty, strategy_id):
    exchange = await channel.get_exchange(config.ORDERS_EXCHANGE)
    
    order = {
        "OrderStrategyId": strategy_id,
        "OrderSecurityId": f"{args.ticker}@{args.market}",
        "OrderType": "LMT",
        "OrderPrice": price,
        "OrderQty": qty,
        "OrderPortfolio": config.ORDER_PORTFOLIO,
        "OrderClientCode": config.ORDER_CLIENT_CODE,
    }
    
    body = json.dumps(order).encode()

    await exchange.publish(
        aio_pika.Message(body=body),
        routing_key="locko.place",
    )
    return strategy_id