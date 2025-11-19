import argparse
import logging
import sys
from pathlib import Path

from binance.error import BinanceAPIException, BinanceRequestException

from trading_bot import BasicBot, BINANCE_FUTURES_TESTNET_URL


def configure_logging(log_dir: str, verbose: bool) -> Path:
    log_dir_path = Path(log_dir)
    log_dir_path.mkdir(parents=True, exist_ok=True)
    log_file = log_dir_path / "trading_bot.log"

    log_level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    return log_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simplified Binance Futures trading bot CLI.")
    parser.add_argument("--api-key", required=True, help="Binance API key")
    parser.add_argument("--api-secret", required=True, help="Binance API secret")
    parser.add_argument("--symbol", required=True, help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--order-type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type",
    )
    parser.add_argument("--quantity", type=float, required=True, help="Order quantity")
    parser.add_argument("--price", type=float, help="Limit price (LIMIT & STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, help="Stop trigger price (STOP_LIMIT)")
    parser.add_argument("--time-in-force", default="GTC", help="Time in force (default GTC)")
    parser.add_argument("--reduce-only", action="store_true", help="Submit as reduce-only order")
    parser.add_argument("--recv-window", type=int, help="Binance recvWindow override (ms)")
    parser.add_argument("--log-dir", default="logs", help="Directory for log files")
    parser.add_argument("--verbose", action="store_true", help="Increase log verbosity")
    parser.add_argument("--no-testnet", action="store_true", help="Use production Futures endpoints")
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if args.quantity <= 0:
        raise ValueError("Quantity must be positive.")

    order_type = args.order_type.upper()
    if order_type == "MARKET":
        if args.price is not None:
            raise ValueError("Price should not be provided for MARKET orders.")
        if args.stop_price is not None:
            raise ValueError("Stop price should not be provided for MARKET orders.")

    if order_type == "LIMIT":
        if args.price is None:
            raise ValueError("Price is required for LIMIT orders.")

    if order_type == "STOP_LIMIT":
        if args.price is None or args.stop_price is None:
            raise ValueError("Both price and stop-price are required for STOP_LIMIT orders.")

    if args.time_in_force and args.time_in_force.upper() not in {"GTC", "IOC", "FOK", "GTX"}:
        raise ValueError("time-in-force must be one of GTC, IOC, FOK, GTX.")


def main() -> None:
    args = parse_args()
    try:
        validate_args(args)
    except ValueError as exc:
        print(f"Input error: {exc}")
        sys.exit(1)

    log_file = configure_logging(args.log_dir, args.verbose)
    logger = logging.getLogger("trading_bot.cli")

    testnet = not args.no_testnet
    if testnet:
        logger.info("Connecting to Binance Futures Testnet: %s", BINANCE_FUTURES_TESTNET_URL)
    else:
        logger.warning("Connecting to Binance Futures production environment.")

    bot = BasicBot(
        api_key=args.api_key,
        api_secret=args.api_secret,
        testnet=testnet,
        logger=logger,
    )

    try:
        bot.ensure_symbol(args.symbol)
    except Exception as exc:
        logger.error("Symbol validation failed: %s", exc)
        print(f"Symbol validation failed: {exc}")
        sys.exit(1)

    try:
        order_type = args.order_type.upper()
        if order_type == "MARKET":
            response = bot.place_market_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                reduce_only=args.reduce_only,
                recv_window=args.recv_window,
            )
        elif order_type == "LIMIT":
            response = bot.place_limit_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                price=args.price,
                time_in_force=args.time_in_force.upper(),
                reduce_only=args.reduce_only,
                recv_window=args.recv_window,
            )
        else:  # STOP_LIMIT
            response = bot.place_stop_limit_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                price=args.price,
                stop_price=args.stop_price,
                time_in_force=args.time_in_force.upper(),
                reduce_only=args.reduce_only,
                recv_window=args.recv_window,
            )

        print("Order submitted successfully:")
        print(json_summary(response))
    except (BinanceAPIException, BinanceRequestException) as exc:
        logger.exception("Binance API error")
        print(f"Binance API error: {exc}")
        sys.exit(2)
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Unexpected error")
        print(f"Unexpected error: {exc}")
        sys.exit(3)
    finally:
        print(f"Logs written to: {log_file}")


def json_summary(response: dict) -> str:
    interesting_keys = [
        "orderId",
        "clientOrderId",
        "symbol",
        "side",
        "type",
        "status",
        "origQty",
        "executedQty",
        "price",
        "avgPrice",
        "updateTime",
    ]
    summary = {key: response.get(key) for key in interesting_keys if key in response}
    return "\n".join(f"  {key}: {value}" for key, value in summary.items())


if __name__ == "__main__":
    main()

