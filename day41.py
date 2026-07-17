import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def get_market_data(ticker, period="1y"):
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period=period)
        current = data["Close"].iloc[-1]
        start = data["Close"].iloc[0]
        change = round(((current - start) / start) * 100, 2)
        return round(current, 2), change, data
    except:
        return 0, 0, None

def display_macro_dashboard():
    print("\n" + "=" * 55)
    print("  MACRO ECONOMIC DASHBOARD")
    print(f"  {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    print("=" * 55)

    # Major Indices
    print("\n--- MAJOR INDICES ---")
    indices = {
        "S&P 500": "SPY",
        "NASDAQ": "QQQ",
        "Dow Jones": "DIA",
        "Russell 2000": "IWM",
        "VIX Fear Index": "^VIX"
    }

    for name, ticker in indices.items():
        price, change, _ = get_market_data(ticker, "1y")
        sign = "+" if change >= 0 else ""
        direction = "UP" if change >= 0 else "DOWN"
        print(f"{name:<20} ${price:<10} {sign}{change}% YTD ({direction})")

    # Sectors
    print("\n--- SECTOR PERFORMANCE (YTD) ---")
    sectors = {
        "Technology": "XLK",
        "Financials": "XLF",
        "Real Estate": "XLRE",
        "Energy": "XLE",
        "Healthcare": "XLV",
        "Consumer Disc": "XLY",
        "Utilities": "XLU"
    }

    for name, ticker in sectors.items():
        price, change, _ = get_market_data(ticker, "1y")
        sign = "+" if change >= 0 else ""
        bar = "+" * int(abs(change) / 2) if change >= 0 else "-" * int(abs(change) / 2)
        color_indicator = "UP  " if change >= 0 else "DOWN"
        print(f"{name:<15} {sign}{change:>7}% {color_indicator} {bar[:20]}")

    # Key Assets
    print("\n--- KEY ASSETS ---")
    assets = {
        "Gold": "GLD",
        "Oil (USO)": "USO",
        "Bitcoin": "BTC-USD",
        "Ethereum": "ETH-USD",
        "US Dollar": "UUP"
    }

    for name, ticker in assets.items():
        price, change, _ = get_market_data(ticker, "1y")
        sign = "+" if change >= 0 else ""
        print(f"{name:<15} ${price:<10} {sign}{change}% YTD")

    # Bonds and Rates
    print("\n--- BONDS & RATES ---")
    bonds = {
        "20yr Treasury": "TLT",
        "Short Term Bond": "SHY",
        "Corp Bonds": "LQD",
        "High Yield": "HYG"
    }

    for name, ticker in bonds.items():
        price, change, _ = get_market_data(ticker, "1y")
        sign = "+" if change >= 0 else ""
        print(f"{name:<20} ${price:<10} {sign}{change}% YTD")

    # Market Sentiment
    print("\n--- MARKET SENTIMENT ---")
    vix_price, _, _ = get_market_data("^VIX", "1mo")
    spy_price, spy_change, _ = get_market_data("SPY", "1mo")

    if vix_price < 15:
        fear_greed = "EXTREME GREED - Market very complacent"
    elif vix_price < 20:
        fear_greed = "GREED - Low volatility, bullish sentiment"
    elif vix_price < 25:
        fear_greed = "NEUTRAL - Normal market conditions"
    elif vix_price < 30:
        fear_greed = "FEAR - Elevated volatility"
    else:
        fear_greed = "EXTREME FEAR - High volatility, panic selling"

    print(f"VIX Level: {vix_price} - {fear_greed}")

    if spy_change > 2:
        market_trend = "BULLISH - Strong upward momentum"
    elif spy_change > 0:
        market_trend = "SLIGHTLY BULLISH - Modest gains"
    elif spy_change > -2:
        market_trend = "SLIGHTLY BEARISH - Modest losses"
    else:
        market_trend = "BEARISH - Significant selling pressure"

    print(f"S&P 500 1mo: {spy_change}% - {market_trend}")

def plot_macro_comparison():
    print("\nGenerating macro comparison chart...")

    tickers = {
        "S&P 500": "SPY",
        "NASDAQ": "QQQ",
        "Gold": "GLD",
        "Bitcoin": "BTC-USD",
        "Oil": "USO"
    }

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    colors = ["#00d4ff", "#00ff88", "#ffaa00", "#ff8800", "#ff4444"]

    for (name, ticker), color in zip(tickers.items(), colors):
        _, _, data = get_market_data(ticker, "1y")
        if data is not None and len(data) > 0:
            normalized = (data["Close"] / data["Close"].iloc[0]) * 100
            ax.plot(data.index, normalized, color=color, linewidth=2, label=name)

    ax.axhline(y=100, color="#888888", linestyle="--", linewidth=1, label="Baseline")
    ax.set_title("Asset Performance Comparison - 1 Year (Normalized to 100)", color="#00d4ff", fontsize=13)
    ax.set_ylabel("Performance (Base 100)", color="#888888")
    ax.tick_params(colors="#888888")
    ax.legend(facecolor="#0f3460", labelcolor="#ffffff")
    ax.grid(True, alpha=0.3)
    for spine in ax.spines.values():
        spine.set_color("#0f3460")

    plt.tight_layout()
    plt.show()

def rotation_analysis():
    print("\n--- SECTOR ROTATION ANALYSIS ---")
    print("Where is smart money flowing right now?\n")

    sectors = {
        "Technology": "XLK",
        "Financials": "XLF",
        "Real Estate": "XLRE",
        "Energy": "XLE",
        "Healthcare": "XLV",
        "Consumer Disc": "XLY",
        "Utilities": "XLU",
        "Materials": "XLB",
        "Industrials": "XLI"
    }

    performances = []
    for name, ticker in sectors.items():
        _, change_1y, data = get_market_data(ticker, "1y")
        _, change_1m, _ = get_market_data(ticker, "1mo")
        performances.append({
            "sector": name,
            "1y": change_1y,
            "1m": change_1m
        })

    performances.sort(key=lambda x: x["1m"], reverse=True)

    print(f"{'Sector':<20} {'1 Month':>10} {'1 Year':>10} {'Signal':>15}")
    print("-" * 60)

    for p in performances:
        sign_1m = "+" if p["1m"] >= 0 else ""
        sign_1y = "+" if p["1y"] >= 0 else ""

        if p["1m"] > 3:
            signal = "MONEY FLOWING IN"
        elif p["1m"] < -3:
            signal = "MONEY FLOWING OUT"
        else:
            signal = "NEUTRAL"

        print(f"{p['sector']:<20} {sign_1m}{p['1m']:>8}% {sign_1y}{p['1y']:>8}% {signal:>15}")

def main():
    while True:
        print("\nMACRO ECONOMIC DASHBOARD")
        print("=" * 55)
        print("1 - Full macro dashboard")
        print("2 - Asset performance comparison chart")
        print("3 - Sector rotation analysis")
        print("4 - Exit")

        choice = input("\nEnter choice (1-4): ")

        if choice == "1":
            display_macro_dashboard()
        elif choice == "2":
            plot_macro_comparison()
        elif choice == "3":
            rotation_analysis()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()