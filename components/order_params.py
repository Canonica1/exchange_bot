from math import floor

def calculate_order_price(args, state, is_buy, min_step):
    if args.price is not None:
        return args.price
    elif args.slippage is not None:
        if is_buy:
            price = state.last_price * (1 + args.slippage / 100)
        else:
            price = state.last_price * (1 - args.slippage / 100)
        return round(price / min_step) * min_step
    else:
        if is_buy:
            return state.best_ask
        else:
            return state.best_bid
        
def calculate_order_qty(args, price, lot_size):
    qty = args.qty
    if args.qty is None:
        qty = floor(abs(args.volume) / (price * lot_size))
        if args.volume < 0:
            qty = -qty
    return qty
