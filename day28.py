import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def get_historical_data(ticker, period="1y"):
    print(f"Fetching historical data for {ticker}...")
    stock = yf.Ticker(ticker)
    data = stock.history(period=period)
    return data

def strategy_moving_average_crossover(data, short=20, long=50):
    data = data.copy()
    data["MA_Short"] = data["Close"].rolling(window=short).mean()
    data["MA_Long"] = data["Close"].rolling(window=long).mean()
    data["Signal"] = 0
    for i in range(1, len(data)):
        if data["MA_Short"].iloc[i] > data["MA_Long"].iloc[i] and \
           data["MA_Short"].iloc[i-1] <= data["MA_Long"].iloc[i-1]:
            data.loc[data.index[i], "Signal"] = 1
        elif data["MA_Short"].iloc[i] < data["MA_Long"].iloc[i] and \
             data["MA_Short"].iloc[i-1] >= data["MA_Long"].iloc[i-1]:
            data.loc[data.index[i], "Signal"] = -1
    return data

def strategy_rsi(data, period=14, oversold=30, overbought=70):
    data = data.copy()
    delta = data["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    data["RSI"] = 100 - (100 / (1 + rs))
    data["Signal"] = 0
    for i in range(1, len(data)):
        if data["RSI"].iloc[i] < oversold and data["RSI"].iloc[i-1] >= oversold:
            data.loc[data.index[i], "Signal"] = 1
        elif data["RSI"].iloc[i] > overbought and data["RSI"].iloc[i-1] <= overbought:
            data.loc[data.index[i], "Signal"] = -1
    return data

def strategy_bollinger_bands(data, period=20):
    data = data.copy()
    data["MA"] = data["Close"].rolling(window=period).mean()
    data["STD"] = data["Close"].rolling(window=period).std()
    data["Upper"] = data["MA"] + (data["STD"] * 2)
    data["Lower"] = data["MA"] - (data["STD"] * 2)
    data["Signal"] = 0
    for i in range(1, len(data)):
        if data["Close"].iloc[i] < data["Lower"].iloc[i] and \
           data["Close"].iloc[i-1] >= data["Lower"].iloc[i-1]:
            data.loc[data.index[i], "Signal"] = 1
        elif data["Close"].iloc[i] > data["Upper"].iloc[i] and \
             data["Close"].iloc[i-1] <= data["Upper"].iloc[i-1]:
            data.loc[data.index[i], "Signal"] = -1
    return data

def backtest(data, initial_capital=10000):
    capital = initial_capital
    shares = 0
    trades = []
    portfolio_values = []

    for i in range(len(data)):
        price = data["Close"].iloc[i]
        signal = data["Signal"].iloc[i]
        date = data.index[i]

        if signal == 1 and capital > 0:
            shares_bought = capital / price
            shares += shares_bought
            capital = 0
            trades.append({
                "date": date,
                "type": "BUY",
                "price": round(price, 2),
                "shares": round(shares_bought, 4)
            })

        elif signal == -1 and shares > 0:
            capital = shares * price
            trades.append({
                "date": date,
                "type": "SELL",
                "price": round(price, 2),
                "capital": round(capital, 2)
            })
            shares = 0

        portfolio_value = capital + (shares * price)
        portfolio_values.append(portfolio_value)

    final_value = capital + (shares * data["Close"].iloc[-1])
    total_return = round(((final_value - initial_capital) / initial_capital) * 100, 2)
    total_trades = len(trades)
    buy_hold_return = round(((data["Close"].iloc[-1] - data["Close"].iloc[0]) / data["Close"].iloc[0]) * 100, 2)

    return {
        "initial_capital": initial_capital,
        "final_value": round(final_value, 2),
        "total_return": total_return,
        "total_trades": total_trades,
        "buy_hold_return": buy_hold_return,
        "trades": trades,
        "portfolio_values": portfolio_values
    }

def display_results(results, ticker, strategy_name, data):
    print("\n" + "=" * 55)
    print(f"  BACKTEST RESULTS - {ticker}")
    print(f"  Strategy: {strategy_name}")
    print("=" * 55)
    print(f"\nInitial Capital:   ${results['initial_capital']}")
    print(f"Final Value:       ${results['final_value']}")
    print(f"Strategy Return:   {'+' if results['total_return'] >= 0 else ''}{results['total_return']}%")
    print(f"Buy and Hold:      {'+' if results['buy_hold_return'] >= 0 else ''}{results['buy_hold_return']}%")
    print(f"Total Trades:      {results['total_trades']}")

    if results['total_return'] > results['buy_hold_return']:
        print("\nRESULT: Strategy BEAT buy and hold")
    elif results['total_return'] < results['buy_hold_return']:
        print("\nRESULT: Strategy UNDERPERFORMED buy and hold")
    else:
        print("\nRESULT: Strategy MATCHED buy and hold")

    if results['trades']:
        print(f"\nLast 5 Trades:")
        for trade in results['trades'][-5:]:
            if trade['type'] == 'BUY':
                print(f"  BUY  - {trade['date'].strftime('%Y-%m-%d')} at ${trade['price']}")
            else:
                print(f"  SELL - {trade['date'].strftime('%Y-%m-%d')} at ${trade['price']}")

    # Plot results
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    fig.patch.set_facecolor("#1a1a2e")
    fig.suptitle(f"{ticker} - {strategy_name} Backtest Results", color="#00d4ff", fontsize=14)

    ax1.set_facecolor("#16213e")
    ax1.plot(data.index, data["Close"], color="#00d4ff", linewidth=1.5, label="Price")
    buys = data[data["Signal"] == 1]
    sells = data[data["Signal"] == -1]
    ax1.scatter(buys.index, buys["Close"], marker="^", color="#00ff88", s=150, zorder=5, label="Buy")
    ax1.scatter(sells.index, sells["Close"], marker="v", color="#ff4444", s=150, zorder=5, label="Sell")
    ax1.set_title("Price with Buy/Sell Signals", color="#00d4ff")
    ax1.set_ylabel("Price ($)", color="#888888")
    ax1.tick_params(colors="#888888")
    ax1.legend(facecolor="#0f3460", labelcolor="#ffffff")
    ax1.grid(True, alpha=0.3)
    for spine in ax1.spines.values():
        spine.set_color("#0f3460")

    ax2.set_facecolor("#16213e")
    portfolio_color = "#00ff88" if results["total_return"] >= 0 else "#ff4444"
    ax2.plot(data.index, results["portfolio_values"], color=portfolio_color, linewidth=2, label="Strategy")
    ax2.axhline(y=results["initial_capital"], color="#888888", linestyle="--", linewidth=1, label="Initial Capital")
    ax2.fill_between(data.index, results["portfolio_values"], results["initial_capital"], alpha=0.2, color=portfolio_color)
    ax2.set_title("Portfolio Value Over Time", color="#00d4ff")
    ax2.set_ylabel("Value ($)", color="#888888")
    ax2.tick_params(colors="#888888")
    ax2.legend(facecolor="#0f3460", labelcolor="#ffffff")
    ax2.grid(True, alpha=0.3)
    for spine in ax2.spines.values():
        spine.set_color("#0f3460")

    plt.tight_layout()
    plt.show()

def main():
    while True:
        print("\nBACKTESTING ENGINE")
        print("=" * 55)
        ticker = input("Enter ticker to backtest (or 'exit'): ").upper()
        if ticker == "EXIT":
            break

        period = input("Period (1y/2y/5y): ") or "1y"
        capital = input("Starting capital (default $10000): ")
        capital = float(capital) if capital else 10000

        print("\nStrategies:")
        print("1 - Moving Average Crossover (20/50 day)")
        print("2 - RSI Strategy (buy under 30, sell over 70)")
        print("3 - Bollinger Bands Strategy")

        strategy_choice = input("\nChoose strategy (1-3): ")

        data = get_historical_data(ticker, period)

        if strategy_choice == "1":
            data = strategy_moving_average_crossover(data)
            strategy_name = "Moving Average Crossover"
        elif strategy_choice == "2":
            data = strategy_rsi(data)
            strategy_name = "RSI Strategy"
        elif strategy_choice == "3":
            data = strategy_bollinger_bands(data)
            strategy_name = "Bollinger Bands"
        else:
            print("Invalid choice.")
            continue

        results = backtest(data, capital)
        display_results(results, ticker, strategy_name, data)

main()