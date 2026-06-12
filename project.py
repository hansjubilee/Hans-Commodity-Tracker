"""
Commodity Price Tracker
CS50P Final Project

A command-line tool that fetches live commodity prices from Yahoo
Finance and supports a simple watchlist with optional logging.
"""
import sys
import csv
import json
import os
from datetime import datetime

import yfinance as yf
from tabulate import tabulate


# Friendly commodity names mapped to Yahoo Finance futures tickers.
COMMODITIES = {
    "crude": "CL=F",
    "brent": "BZ=F",
    "natgas": "NG=F",
    "gold": "GC=F",
    "silver": "SI=F",
    "copper": "HG=F",
    "wheat": "ZW=F",
    "corn": "ZC=F",
    "soybeans": "ZS=F",
    "coffee": "KC=F",
    "sugar": "SB=F",
    "cocoa": "CC=F",
    "cotton": "CT=F",
}

WATCHLIST_FILE = "watchlist.json"
LOG_FILE = "price_log.csv"


def get_ticker(name):
    """Convert a friendly commodity name to a Yahoo Finance ticker."""
    if not name:
        raise ValueError("commodity name cannot be empty")
    key = name.strip().lower()
    if key not in COMMODITIES:
        raise ValueError(f"unknown commodity: {name}")
    return COMMODITIES[key]


def get_price(name):
    """Fetch the latest price for a commodity and return a dict of details."""
    ticker = get_ticker(name)
    data = yf.Ticker(ticker).history(period="5d")

    if len(data) == 0:
        raise RuntimeError(f"no data available for {name}")

    price = float(data["Close"].iloc[-1])
    if len(data) >= 2:
        previous = float(data["Close"].iloc[-2])
    else:
        previous = price

    change = price - previous
    pct = (change / previous * 100) if previous else 0.0

    return {
        "name": name,
        "ticker": ticker,
        "price": round(price, 2),
        "change": round(change, 2),
        "percent": round(pct, 2),
    }


def format_quotes(quotes):
    """Format a list of quote dicts as a readable table."""
    if not quotes:
        return "No quotes to display."

    rows = []
    for q in quotes:
        if q["change"] > 0:
            arrow = "up"
        elif q["change"] < 0:
            arrow = "down"
        else:
            arrow = "flat"
        rows.append([
            q["name"],
            q["ticker"],
            f"{q['price']:.2f}",
            f"{q['change']:+.2f}",
            f"{q['percent']:+.2f}%",
            arrow,
        ])

    headers = ["Commodity", "Ticker", "Price", "Change", "Percent", "Direction"]
    return tabulate(rows, headers=headers, tablefmt="grid", disable_numparse=True)


def load_watchlist():
    """Load the watchlist from disk, returning an empty list if missing."""
    if not os.path.exists(WATCHLIST_FILE):
        return []
    with open(WATCHLIST_FILE) as f:
        return json.load(f)


def save_watchlist(watchlist):
    """Save the watchlist to disk as JSON."""
    with open(WATCHLIST_FILE, "w") as f:
        json.dump(watchlist, f, indent=2)


def log_prices(quotes):
    """Append the current quotes to a CSV log."""
    file_exists = os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "name", "ticker", "price", "change", "percent"])
        timestamp = datetime.now().isoformat(timespec="seconds")
        for q in quotes:
            writer.writerow([timestamp, q["name"], q["ticker"], q["price"], q["change"], q["percent"]])


def main():
    if len(sys.argv) < 2:
        print("Usage: python project.py <command> [arguments]")
        print("Commands: price, watch, add, remove, list")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "list":
        print("Available commodities:")
        for name, ticker in COMMODITIES.items():
            print(f"  {name:<10} {ticker}")
        return

    if command == "price":
        if len(sys.argv) < 3:
            print("Usage: python project.py price <commodity> [<commodity> ...]")
            sys.exit(1)
        quotes = []
        for name in sys.argv[2:]:
            try:
                quotes.append(get_price(name))
            except (ValueError, RuntimeError) as e:
                print(f"Error fetching {name}: {e}")
        if quotes:
            print(format_quotes(quotes))
            log_prices(quotes)
        return

    if command == "watch":
        watchlist = load_watchlist()
        if not watchlist:
            print("Your watchlist is empty. Add items with: python project.py add <commodity>")
            return
        quotes = []
        for name in watchlist:
            try:
                quotes.append(get_price(name))
            except (ValueError, RuntimeError) as e:
                print(f"Error fetching {name}: {e}")
        if quotes:
            print(format_quotes(quotes))
            log_prices(quotes)
        return

    if command == "add":
        if len(sys.argv) < 3:
            print("Usage: python project.py add <commodity>")
            sys.exit(1)
        name = sys.argv[2].lower()
        try:
            get_ticker(name)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
        watchlist = load_watchlist()
        if name in watchlist:
            print(f"{name} is already on your watchlist")
            return
        watchlist.append(name)
        save_watchlist(watchlist)
        print(f"Added {name} to watchlist")
        return

    if command == "remove":
        if len(sys.argv) < 3:
            print("Usage: python project.py remove <commodity>")
            sys.exit(1)
        name = sys.argv[2].lower()
        watchlist = load_watchlist()
        if name not in watchlist:
            print(f"{name} is not on your watchlist")
            return
        watchlist.remove(name)
        save_watchlist(watchlist)
        print(f"Removed {name} from watchlist")
        return

    print(f"Unknown command: {command}")
    print("Commands: price, watch, add, remove, list")
    sys.exit(1)


if __name__ == "__main__":
    main()
