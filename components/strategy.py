import asyncio
import aio_pika
from components import config
from components.models import MarketState, OrderState, TradesState
from components.market_listeners import listen_ticks, listen_orderbook, listen_trades, listen_status
from components.order_params import calculate_order_price, calculate_order_qty
from components.order import place_order
from components.instruments import load_lot_size, load_min_step
from datetime import datetime

def generate_strategy_id(args):
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{config.NAME}_{args.ticker}_{now}"

def print_result(order_state, trades_state, lot_size):
    summary = trades_state.trades.get(order_state.order_id)
    filled_qty = summary.filled_qty if summary else 0
    filled_volume = summary.filled_volume if summary else 0
    trades_count = summary.trades_count if summary else 0
    avg_price = filled_volume / (filled_qty * lot_size) if filled_qty else 0
    cancelled = "заявка отменена, " if summary is None else ""

    print(
        f"Ордер {order_state.order_id} ({order_state.security}, {order_state.side}): "
        f"{cancelled}исполнено {filled_qty:g} лотов на {filled_volume:.2f} RUB, "
        f"средняя цена {avg_price:.5f}. Количество сделок: {trades_count}"
    )

async def run_strategy(args):
    lot_size = load_lot_size(args.ticker)
    min_step = load_min_step(args.ticker)
    
    strategy_id = generate_strategy_id(args)
    # logging.basicConfig(level=logging.DEBUG)
    connection = await aio_pika.connect_robust(config.RABBITMQ_URL)
    is_data_gathered = asyncio.Event()

    state = MarketState()
    order_state = OrderState(strategy_id)
    trades_state = TradesState()
    async with connection:
        market_channel = await connection.channel()
        trades_channel = await connection.channel()
        status_channel = await connection.channel()
        publisher_channel = await connection.channel(publisher_confirms=True)
        await market_channel.set_qos(prefetch_count=1)
        await trades_channel.set_qos(prefetch_count=1)
        await status_channel.set_qos(prefetch_count=1)

        market_tasks = []
        if args.price is None:
            if args.slippage is not None:
                market_tasks.append(asyncio.create_task(listen_ticks(market_channel, args, state, is_data_gathered, strategy_id)))
            elif args.best_quote:
                market_tasks.append(asyncio.create_task(listen_orderbook(market_channel, args, state, is_data_gathered, strategy_id)))

        if market_tasks:
            await is_data_gathered.wait()
            
            for task in market_tasks:
                task.cancel()
            await asyncio.gather(*market_tasks, return_exceptions=True)
        
        order_finished = asyncio.Event()
        trades_finished = asyncio.Event()
        trades_ready = asyncio.Event()
        status_ready = asyncio.Event()
        
        is_buy = args.qty > 0 if args.qty is not None else args.volume > 0
        price = calculate_order_price(args, state, is_buy, min_step)
        qty = calculate_order_qty(args, price, lot_size)
        
        order_tasks = [
            asyncio.create_task(listen_trades(trades_channel, trades_state, order_state, trades_finished, trades_ready, strategy_id)),
            asyncio.create_task(listen_status(status_channel, order_state, trades_state, strategy_id, order_finished, trades_finished, status_ready)),
        ]

        await trades_ready.wait()
        await status_ready.wait()
        await place_order(publisher_channel, args, price, qty, strategy_id)
        
        await order_finished.wait()
        if order_state.status != "Cancelled":
            try:
                await asyncio.wait_for(trades_finished.wait(), timeout=5)
            except asyncio.TimeoutError:
                print("Не все трейды дошли за 5 секунд")
            
        for task in order_tasks:
            task.cancel()
        await asyncio.gather(*order_tasks, return_exceptions=True)
        print_result(order_state, trades_state, lot_size)
