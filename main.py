from components.parser import parse_args
from components.strategy import run_strategy
import asyncio


def main():
    args = parse_args()
    asyncio.run(run_strategy(args))


if __name__ == "__main__":
    main()
