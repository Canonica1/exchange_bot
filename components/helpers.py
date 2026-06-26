def all_trades_received(order_state, trades_state):
    summary = trades_state.trades.get(order_state.order_id)
    traded_qty = summary.filled_qty if summary else 0
    return order_state.is_final() and traded_qty >= order_state.filled_qty
