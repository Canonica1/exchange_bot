from components import config
from components.helpers import all_trades_received
from components.market_state import has_needed_market_data
import json 

async def listen_ticks(channel, args, state, is_data_gathered, strategy_id):
    queue = await channel.declare_queue(f'{strategy_id}_ticks', durable=False, auto_delete=True, arguments=config.QUEUE_ARGUMENTS)
    await queue.bind(config.TICKS_EXCHANGE)
    
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                data = json.loads(message.body)
                
                if data["securityId"] == args.ticker and data["securityExchange"] == args.market:
                    state.last_price = data["price"]
                    
                if has_needed_market_data(args, state):
                    is_data_gathered.set()

async def listen_orderbook(channel, args, state, is_data_gathered, strategy_id):
    queue = await channel.declare_queue(f'{strategy_id}_orderbook', durable=False, auto_delete=True, arguments=config.QUEUE_ARGUMENTS)
    await queue.bind(config.ORDERBOOKS_EXCHANGE)
    
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                data = json.loads(message.body)
                
                if data["ticker"] == args.ticker and data["market"] == args.market:
                    state.best_bid = data["bid_prices"][0]
                    state.best_ask = data["ask_prices"][0]
                    
                if has_needed_market_data(args, state):
                    is_data_gathered.set()
                    
async def listen_trades(channel, trades_state, order_state, trades_finished, trades_ready, strategy_id):
    queue = await channel.declare_queue(f'{strategy_id}_trades', durable=False, auto_delete=True, arguments=config.QUEUE_ARGUMENTS)
    await queue.bind(config.TRADES_EXCHANGE)
    trades_ready.set()
    
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                data = json.loads(message.body)
                if order_state.order_id is not None and order_state.order_id != data['orderid']:
                    continue
                trades_state.add_trade(data)
                if all_trades_received(order_state, trades_state):
                    trades_finished.set()
                
async def listen_status(channel, order_state, trades_state, strategy_id, order_finished, trades_finished, status_ready):
    queue = await channel.declare_queue(f'{strategy_id}_status', durable=False, auto_delete=True, arguments=config.QUEUE_ARGUMENTS)
    await queue.bind(config.STATUS_EXCHANGE, routing_key=config.STATUS_ROUTING_KEY)
    status_ready.set()
    
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                data = json.loads(message.body)
                if data["strategyName"] == strategy_id:
                    order_state.update(data)
                    if order_state.is_final():
                        order_finished.set()
                    if all_trades_received(order_state, trades_state):
                        trades_finished.set()
