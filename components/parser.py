import argparse
def validate_args(parser, args):
    if (args.ticker, args.market) not in [("SBER", "TQBR"), ("CNYRUB_TOM", "CETS")]:
        parser.error("Поддерживаемые инструменты: SBER@TQBR, CNYRUB_TOM@CETS")

    if args.qty is None and args.volume is None:
        parser.error("Укажите --qty or --volume")

    if args.qty == 0:
        parser.error("--qty должен быть ненулевым")

    if args.volume == 0:
        parser.error("--volume должен быть ненулевым")

    if args.price is None and args.slippage is None and not args.best_quote:
        parser.error("Укажите --price, --slippage или --best-quote")

    if args.price is not None and args.price <= 0:
        parser.error("--price должен быть больше 0")

    if args.slippage is not None and args.slippage < 0:
        parser.error("--slippage должен быть >= 0")

def parse_args():
    parser = argparse.ArgumentParser(description="Vanilla trading bot")
    parser.add_argument("--ticker", required=True)
    parser.add_argument("--market", required=True)
    parser.add_argument("--qty", type=int)
    parser.add_argument("--volume", type=float)
    parser.add_argument("--price", type=float)
    parser.add_argument("--slippage", type=float)
    parser.add_argument("--best-quote", action="store_true")
    args = parser.parse_args()
    validate_args(parser, args)
    return args

if __name__ == "__main__":
    pars = parse_args()
    print(pars.best_quote)
