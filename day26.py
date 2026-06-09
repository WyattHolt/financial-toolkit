import yfinance as yf
import json
import os
from datetime import datetime

CRYPTO_FILE = "crypto.json"

def load_crypto():
    if os.path.exists(CRYPTO_FILE):
        with open(CRYPTO_FILE, "r") as f:
            return json.load(f)
    return {}

def save_crypto(crypto):
    with open(CRYPTO_FILE, "w") as f:
        json.dump(crypto, f, indent=4)
    print("Crypto portfolio saved.")

def get_crypto_price(ticker):
    try:
        crypto = yf.Ticker(ticker)
        info = crypto.info
        return info.get("currentPrice", 0)
    except:
        return 0

def view_crypto(crypto):
    if not crypto:
        print("\nNo crypto in your portfolio yet.")
        return

    print("\n" + "=" * 55)
    print("        CRYPTO PORTFOLIO TRACKER")
    print("=" * 55)

    total_invested = 0
    total_value = 0

    for ticker, data in crypto.items():
        current_price = get_crypto_price(ticker)
        amount = data["amount"]
        avg_cost = data["avg_cost"]
        invested = round(amount * avg_cost, 2)
        value = round(amount * current_price, 2)
        gain = round(value - invested, 2)
        gain_sign = "+" if gain >= 0 else ""

        if avg_cost > 0:
            pct = round(((current_price - avg_cost) / avg_cost) * 100, 2)
        else:
            pct = 0

        total_invested += invested
        total_value += value

        print(f"\nCrypto:          {ticker}")
        print(f"Amount Held:     {amount}")
        print(f"Avg Cost:        ${avg_cost}")
        print(f"Current Price:   ${round(current_price, 2)}")
        print(f"Amount Invested: ${invested}")
        print(f"Current Value:   ${value}")
        print(f"Gain/Loss:       {gain_sign}${gain} ({gain_sign}{pct}%)")
        print("-" * 40)

    total_gain = round(total_value - total_invested, 2)
    total_sign = "+" if total_gain >= 0 else ""
    if total_invested > 0:
        total_pct = round(((total_value - total_invested) / total_invested) * 100, 2)
    else:
        total_pct = 0

    print("\n" + "=" * 55)
    print("CRYPTO SUMMARY")
    print("=" * 55)
    print(f"Total Invested:  ${round(total_invested, 2)}")
    print(f"Current Value:   ${round(total_value, 2)}")
    print(f"Total Gain/Loss: {total_sign}${total_gain} ({total_sign}{total_pct}%)")
    print("=" * 55)

def add_crypto(crypto):
    print("\nADD CRYPTO")
    print("Common tickers: BTC-USD, ETH-USD, SOL-USD, BNB-USD, DOGE-USD")
    ticker = input("Enter crypto ticker (e.g. BTC-USD): ").upper()
    amount = float(input("Enter amount held (e.g. 0.5): "))
    avg_cost = float(input("Enter average cost per coin: $"))
    crypto[ticker] = {"amount": amount, "avg_cost": avg_cost}
    save_crypto(crypto)

    current_price = get_crypto_price(ticker)
    print(f"\nAdded {ticker}")
    print(f"Current Price: ${round(current_price, 2)}")
    print(f"Your Value: ${round(amount * current_price, 2)}")

def remove_crypto(crypto):
    if not crypto:
        print("\nNo crypto to remove.")
        return
    view_crypto(crypto)
    ticker = input("\nEnter ticker to remove: ").upper()
    if ticker in crypto:
        del crypto[ticker]
        save_crypto(crypto)
        print(f"{ticker} removed.")
    else:
        print("Ticker not found.")

def crypto_analysis(crypto):
    if not crypto:
        print("\nNo crypto to analyze.")
        return

    print("\n" + "=" * 55)
    print("  CRYPTO MARKET ANALYSIS")
    print("=" * 55)

    for ticker in crypto.keys():
        print(f"\nFetching data for {ticker}...")
        stock = yf.Ticker(ticker)
        history = stock.history(period="1mo")
        info = stock.info

        current_price = info.get("currentPrice", 0)
        week_high = info.get("fiftyTwoWeekHigh", 0)
        week_low = info.get("fiftyTwoWeekLow", 0)

        if len(history) > 0:
            price_1w = round(((current_price - history["Close"].iloc[-5]) / history["Close"].iloc[-5]) * 100, 2)
            price_1m = round(((current_price - history["Close"].iloc[0]) / history["Close"].iloc[0]) * 100, 2)
        else:
            price_1w = 0
            price_1m = 0

        week_sign = "+" if price_1w >= 0 else ""
        month_sign = "+" if price_1m >= 0 else ""

        print(f"\n{ticker}")
        print(f"Current Price:  ${round(current_price, 2)}")
        print(f"52W High:       ${week_high}")
        print(f"52W Low:        ${week_low}")
        print(f"1 Week Change:  {week_sign}{price_1w}%")
        print(f"1 Month Change: {month_sign}{price_1m}%")

        if price_1m > 10:
            sentiment = "BULLISH - Strong upward momentum over last month"
        elif price_1m < -10:
            sentiment = "BEARISH - Significant decline over last month"
        else:
            sentiment = "NEUTRAL - Consolidating in tight range"

        print(f"Sentiment:      {sentiment}")
        print("-" * 40)

def combined_summary(crypto):
    import json as json_module
    print("\n" + "=" * 55)
    print("  TOTAL WEALTH SUMMARY")
    print("=" * 55)

    stock_total = 0
    crypto_total = 0

    if os.path.exists("portfolio.json"):
        with open("portfolio.json", "r") as f:
            portfolio = json_module.load(f)
        for ticker, data in portfolio.items():
            stock = yf.Ticker(ticker)
            info = stock.info
            price = info.get("currentPrice", 0)
            stock_total += data["shares"] * price

    for ticker, data in crypto.items():
        price = get_crypto_price(ticker)
        crypto_total += data["amount"] * price

    total = round(stock_total + crypto_total, 2)
    stock_total = round(stock_total, 2)
    crypto_total = round(crypto_total, 2)

    stock_pct = round((stock_total / total) * 100, 1) if total > 0 else 0
    crypto_pct = round((crypto_total / total) * 100, 1) if total > 0 else 0

    print(f"\nStock Portfolio:  ${stock_total} ({stock_pct}%)")
    print(f"Crypto Portfolio: ${crypto_total} ({crypto_pct}%)")
    print(f"Total Net Worth:  ${total}")
    print("=" * 55)

def main():
    crypto = load_crypto()

    while True:
        print("\nCRYPTO TRACKER")
        print("=" * 55)
        print("1 - View crypto portfolio")
        print("2 - Add crypto")
        print("3 - Remove crypto")
        print("4 - Crypto market analysis")
        print("5 - Total wealth summary (stocks + crypto)")
        print("6 - Exit")

        choice = input("\nEnter choice (1-6): ")

        if choice == "1":
            view_crypto(crypto)
        elif choice == "2":
            add_crypto(crypto)
            crypto = load_crypto()
        elif choice == "3":
            remove_crypto(crypto)
            crypto = load_crypto()
        elif choice == "4":
            crypto_analysis(crypto)
        elif choice == "5":
            combined_summary(crypto)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()