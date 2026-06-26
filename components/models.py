from dataclasses import dataclass, field

@dataclass
class MarketState:
    last_price: float | None = None
    best_bid: float | None = None
    best_ask: float | None = None

@dataclass
class OrderState:
    strategy_id: str
    order_id: int | None = None
    status: str | None = None
    filled_qty: float = 0
    remaining_qty: float | None = None
    side: str | None = None
    price: float | None = None
    security: str | None = None

    def is_final(self):
        return self.status in ("Filled", "Cancelled")
    
    def update(self, data):
        self.order_id = data.get("orderId")
        self.status = data.get("status")
        self.filled_qty = data.get("filledQty", 0)
        self.remaining_qty = data.get("remainingQty")
        self.side = data.get("tradeSide")
        self.price = data.get("price")
        self.security = data.get("securityName")
        
@dataclass
class TradeSummary:
    filled_qty: float = 0
    filled_volume: float = 0
    trades_count: int = 0

    def add(self, trade):
        self.filled_qty += trade["qty"]
        self.filled_volume += trade["volume"]
        self.trades_count += 1
        
@dataclass
class TradesState:
    trades: dict[int, TradeSummary] = field(default_factory=dict)
    
    def add_trade(self, trade):
        order_id = trade["orderid"]
        if order_id not in self.trades:
            self.trades[order_id] = TradeSummary()
        self.trades[order_id].add(trade)