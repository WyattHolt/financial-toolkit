import matplotlib.pyplot as plt
import yfinance as yf

def stock_dashboard(ticker):
    # Fetch live data
    stock = yf.Ticker(ticker)
    data = stock.history(period="3mo")
    info = stock.info

    # Calculate moving averages
    data["MA20"] = data["Close"].rolling(window=20).mean()
    data["MA50"] = data["Close"].rolling(window=50).mean()

    # Generate buy and sell signals
    data["Signal"] = 0
    for i in range(1, len(data)):
        # Buy signal - price crosses above MA20
        if data["Close"].iloc[i] > data["MA20"].iloc[i] and \
           data["Close"].iloc[i-1] < data["MA20"].iloc[i-1]:
            data.loc[data.index[i], "Signal"] = 1

        # Sell signal - price crosses below MA20
        if data["Close"].iloc[i] < data["MA20"].iloc[i] and \
           data["Close"].iloc[i-1] > data["MA20"].iloc[i-1]:
            data.loc[data.index[i], "Signal"] = -1

    # Separate buy and sell points
    buy_signals = data[data["Signal"] == 1]
    sell_signals = data[data["Signal"] == -1]

    # Create dashboard
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    fig.suptitle(ticker + " - Signal Dashboard", fontsize=16, fontweight="bold")

    # Chart 1 - Price with signals
    ax1.plot(data.index, data["Close"], color="blue", linewidth=2, label="Price")
    ax1.plot(data.index, data["MA20"], color="orange", linewidth=1.5, label="20 Day MA")
    ax1.plot(data.index, data["MA50"], color="red", linewidth=1.5, label="50 Day MA")

    # Plot buy signals as green arrows
    ax1.scatter(buy_signals.index, buy_signals["Close"],
                marker="^", color="green", s=200, zorder=5, label="Buy Signal")

    # Plot sell signals as red arrows
    ax1.scatter(sell_signals.index, sell_signals["Close"],
                marker="v", color="red", s=200, zorder=5, label="Sell Signal")

    ax1.set_title("90 Day Price History with Buy/Sell Signals")
    ax1.set_ylabel("Price ($)")
    ax1.legend()
    ax1.grid(True)

    # Chart 2 - Volume
    ax2.bar(data.index, data["Volume"], color="green", alpha=0.7)
    ax2.set_title("90 Day Trading Volume")
    ax2.set_ylabel("Volume")
    ax2.grid(True)

    # Print key stats and signals
    print("=" * 40)
    print("SIGNAL DASHBOARD —", ticker)
    print("=" * 40)
    pythonprint("Current Price: $", info.get("currentPrice", "N/A"))
    print("52 Week High: $", info.get("fiftyTwoWeekHigh", "N/A"))
    print("52 Week Low: $", info.get("fiftyTwoWeekLow", "N/A"))
    print("Buy Signals Last 90 Days:", len(buy_signals))
    print("Sell Signals Last 90 Days:", len(sell_signals))
    print("=" * 40)

    plt.tight_layout()
    plt.show()

# Run your dashboard
ticker = input("Enter stock ticker: ")
stock_dashboard(ticker)