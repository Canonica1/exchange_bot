def has_needed_market_data(args, state):
    if args.price is not None:
        return True
    if args.slippage is not None:
        return state.last_price is not None
    if args.best_quote:
        return state.best_bid is not None and state.best_ask is not None
    return False
