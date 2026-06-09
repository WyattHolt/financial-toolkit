import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import json
import os
import pandas as pd
from datetime import datetime

PORTFOLIO_FILE = "portfolio.json"

def load_portfolio():
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    return {"PLTR": {"shares": 5, "avg_cost": 145.00}}

def get_portfolio_history(portfolio, period="3mo"):
    print("Fetching historical data for your portfolio...")
    combined = None

    for ticker, data in portfolio.items():
        shares = data["shares"]
        print(f"Loading {ticker}...")
        stock = yf.Ticker(ticker)
        history = stock.history(period=period)
        value = history["Close"] * shares

        if combined is None:
            combined = value.copy()
        else:
            combined = combined.add(value, fill_value=0)

    return combined

def calculate_invested(portfolio):
    total = 0
    for ticker, data in portfolio.items():
        total += data["shares"] * data["avg_cost"]
    return round(total, 2)

def plot_portfolio_performance(portfolio):
    print("\nBuilding your portfolio performance chart...")

    history_3mo = get_portfolio_history(portfolio, "3mo")
    history_1mo = get_portfolio_history(portfolio, "1mo")
    history_1wk = get_portfolio_history(portfolio, "5d")

    total_invested = calculate_invested(portfolio)
    current_value = round(history_3mo.iloc[-1], 2)
    total_gain = round(current_value - total_invested, 2)
    total_pct = round(((current_value - total_invested) / total_invested) * 100, 2)
    gain_sign = "+" if total_gain >= 0 else ""

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.patch.set_facecolor("#1a1a2e")
    fig.suptitle(
        "Portfolio Performance Dashboard\n" +
        "Total Invested: $" + str(total_invested) +
        " | Current Value: $" + str(current_value) +
        " | " + gain_sign + "$" + str(total_gain) +
        " (" + gain_sign + str(total_pct) + "%)",
        fontsize=13,
        color="#00d4ff",
        fontweight="bold"
    )

    # Chart 1 - 3 Month Portfolio Value
    ax1 = axes[0, 0]
    ax1.set_facecolor("#16213e")
    color1 = "#00ff88" if history_3mo.iloc[-1] >= history_3mo.iloc[0] else "#ff4444"
    ax1.plot(history_3mo.index, history_3mo.values, color=color1, linewidth=2)
    ax1.axhline(y=total_invested, color="#888888", linestyle="--", linewidth=1, label="Invested")
    ax1.fill_between(history_3mo.index, history_3mo.values, total_invested,
                     alpha=0.2, color=color1)
    ax1.set_title("3 Month Performance", color="#00d4ff", fontsize=11)
    ax1.set_ylabel("Portfolio Value ($)", color="#888888")
    ax1.tick_params(colors="#888888")
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax1.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
    ax1.legend(facecolor="#0f3460", labelcolor="#888888")
    ax1.grid(True, alpha=0.3)
    for spine in ax1.spines.values():
        spine.set_color("#0f3460")

    # Chart 2 - 1 Month Portfolio Value
    ax2 = axes[0, 1]
    ax2.set_facecolor("#16213e")
    color2 = "#00ff88" if history_1mo.iloc[-1] >= history_1mo.iloc[0] else "#ff4444"
    ax2.plot(history_1mo.index, history_1mo.values, color=color2, linewidth=2)
    ax2.axhline(y=total_invested, color="#888888", linestyle="--", linewidth=1, label="Invested")
    ax2.fill_between(history_1mo.index, history_1mo.values, total_invested,
                     alpha=0.2, color=color2)
    ax2.set_title("1 Month Performance", color="#00d4ff", fontsize=11)
    ax2.set_ylabel("Portfolio Value ($)", color="#888888")
    ax2.tick_params(colors="#888888")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax2.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
    ax2.legend(facecolor="#0f3460", labelcolor="#888888")
    ax2.grid(True, alpha=0.3)
    for spine in ax2.spines.values():
        spine.set_color("#0f3460")

    # Chart 3 - 1 Week Performance
    ax3 = axes[1, 0]
    ax3.set_facecolor("#16213e")
    color3 = "#00ff88" if history_1wk.iloc[-1] >= history_1wk.iloc[0] else "#ff4444"
    ax3.plot(history_1wk.index, history_1wk.values, color=color3, linewidth=2, marker="o")
    ax3.axhline(y=total_invested, color="#888888", linestyle="--", linewidth=1, label="Invested")
    ax3.fill_between(history_1wk.index, history_1wk.values, total_invested,
                     alpha=0.2, color=color3)
    ax3.set_title("1 Week Performance", color="#00d4ff", fontsize=11)
    ax3.set_ylabel("Portfolio Value ($)", color="#888888")
    ax3.tick_params(colors="#888888")
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45)
    ax3.legend(facecolor="#0f3460", labelcolor="#888888")
    ax3.grid(True, alpha=0.3)
    for spine in ax3.spines.values():
        spine.set_color("#0f3460")

    # Chart 4 - Individual Stock Contribution
    ax4 = axes[1, 1]
    ax4.set_facecolor("#16213e")
    labels = []
    values = []
    colors = ["#00d4ff", "#00ff88", "#ff4444", "#ffaa00", "#aa44ff",
              "#ff44aa", "#44ffaa", "#4444ff", "#ffff44", "#ff8844"]

    for i, (ticker, data) in enumerate(portfolio.items()):
        stock = yf.Ticker(ticker)
        info = stock.info
        current_price = info.get("currentPrice", 0)
        value = round(data["shares"] * current_price, 2)
        labels.append(ticker)
        values.append(value)

    wedges, texts, autotexts = ax4.pie(
        values,
        labels=labels,
        colors=colors[:len(labels)],
        autopct="%1.1f%%",
        textprops={"color": "#ffffff"},
        pctdistance=0.85
    )
    for text in texts:
        text.set_color("#00d4ff")
    ax4.set_title("Portfolio Allocation", color="#00d4ff", fontsize=11)

    plt.tight_layout()
    plt.subplots_adjust(top=0.88)
    plt.show()

def main():
    portfolio = load_portfolio()

    if not portfolio:
        print("No portfolio found. Add stocks using day8.py first.")
        return

    print("=" * 55)
    print("  PORTFOLIO PERFORMANCE CHARTS")
    print("=" * 55)
    print("\nYour portfolio:")
    for ticker, data in portfolio.items():
        print(f"  {ticker}: {data['shares']} shares at ${data['avg_cost']}")

    print("\nGenerating your performance dashboard...")
    plot_portfolio_performance(portfolio)

main()