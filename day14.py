import yfinance as yf
from datetime import datetime

# Your screening universe - stocks to scan
STOCK_UNIVERSE = [
    "AAPL", "GOOGL", "MSFT", "TSLA", "NVDA",
    "AMZN", "META", "PLTR", "COIN", "SQ",
    "SOFI", "HOOD", "AMD", "INTC", "PYPL",
    "V", "MA", "JPM", "BAC", "GS",
    "BRK-B", "VOO", "QQQ", "SPY", "ARK"
]

def get_stock_data(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "ticker": ticker,
            "name": info.get("longName", "N/A"),
            "price": info.get("currentPrice", 0),
            "pe_ratio": info.get("trailingPE", 0),
            "market_cap": info.get("marketCap", 0),
            "52w_high": info.get("fiftyTwoWeekHigh", 0),
            "52w_low": info.get("fiftyTwoWeekLow", 0),
            "volume": info.get("volume", 0),
            "dividend_yield": info.get("dividendYield", 0),
            "profit_margin": info.get("profitMargins", 0)
        }
    except:
        return None

def screen_stocks(criteria):
    print("\nScanning stocks... this may take a moment.")
    print("=" * 60)
    results = []

    for ticker in STOCK_UNIVERSE:
        print(f"Scanning {ticker}...")
        data = get_stock_data(ticker)
        if data is None:
            continue

        passed = True

        # Check each criteria
        if "max_pe" in criteria and data["pe_ratio"]:
            if data["pe_ratio"] > criteria["max_pe"]:
                passed = False

        if "min_pe" in criteria and data["pe_ratio"]:
            if data["pe_ratio"] < criteria["min_pe"]:
                passed = False

        if "max_price" in criteria:
            if data["price"] > criteria["max_price"]:
                passed = False

        if "min_price" in criteria:
            if data["price"] < criteria["min_price"]:
                passed = False

        if "max_market_cap" in criteria:
            if data["market_cap"] > criteria["max_market_cap"]:
                passed = False

        if "min_market_cap" in criteria:
            if data["market_cap"] < criteria["min_market_cap"]:
                passed = False

        if "near_52w_low" in criteria:
            if data["52w_low"] > 0 and data["price"] > 0:
                pct_above_low = ((data["price"] - data["52w_low"]) / data["52w_low"]) * 100
                if pct_above_low > criteria["near_52w_low"]:
                    passed = False

        if passed:
            results.append(data)

    return results

def display_results(results):
    if not results:
        print("\nNo stocks matched your criteria.")
        return

    print(f"\n{'=' * 60}")
    print(f"SCREENER RESULTS — {len(results)} stocks found")
    print(f"{'=' * 60}")

    for stock in results:
        market_cap_b = round(stock["market_cap"] / 1_000_000_000, 2) if stock["market_cap"] else "N/A"
        pe = round(stock["pe_ratio"], 2) if stock["pe_ratio"] else "N/A"
        print(f"\nTicker:      {stock['ticker']}")
        print(f"Company:     {stock['name']}")
        print(f"Price:       ${stock['price']}")
        print(f"PE Ratio:    {pe}")
        print(f"Market Cap:  ${market_cap_b}B")
        print(f"52W High:    ${stock['52w_high']}")
        print(f"52W Low:     ${stock['52w_low']}")
        print("-" * 40)

def main():
    print("=" * 60)
    print("       STOCK SCREENER")
    print("=" * 60)

    while True:
        print("\nChoose a screening strategy:")
        print("1 - Value Stocks (Low PE ratio under 20)")
        print("2 - Near 52 Week Low (potential bounce plays)")
        print("3 - Large Cap Tech (Market cap over $100B)")
        print("4 - Custom Screen (set your own criteria)")
        print("5 - Exit")

        choice = input("\nEnter choice (1-5): ")

        if choice == "1":
            criteria = {"min_pe": 1, "max_pe": 20}
            results = screen_stocks(criteria)
            display_results(results)

        elif choice == "2":
            criteria = {"near_52w_low": 15}
            results = screen_stocks(criteria)
            display_results(results)

        elif choice == "3":
            criteria = {"min_market_cap": 100_000_000_000}
            results = screen_stocks(criteria)
            display_results(results)

        elif choice == "4":
            print("\nCustom Screen — press Enter to skip any criteria")
            criteria = {}

            max_pe = input("Maximum PE ratio (e.g. 25): ")
            if max_pe:
                criteria["max_pe"] = float(max_pe)

            min_pe = input("Minimum PE ratio (e.g. 5): ")
            if min_pe:
                criteria["min_pe"] = float(min_pe)

            max_price = input("Maximum stock price (e.g. 200): ")
            if max_price:
                criteria["max_price"] = float(max_price)

            min_price = input("Minimum stock price (e.g. 10): ")
            if min_price:
                criteria["min_price"] = float(min_price)

            near_low = input("Max % above 52 week low (e.g. 10): ")
            if near_low:
                criteria["near_52w_low"] = float(near_low)

            results = screen_stocks(criteria)
            display_results(results)

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")

main()