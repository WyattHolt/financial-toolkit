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

    # Create dashboard with 2 charts
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    fig.suptitle(ticker + " - Professional Dashboard", fontsize=16, fontweight="bold")

    # Chart 1 - Price with moving averages
    ax1.plot(data.index, data["Close"], color="blue", linewidth=2, label="Price")
    ax1.plot(data.index, data["MA20"], color="orange", linewidth=1.5, label="20 Day MA")
    ax1.plot(data.index, data["MA50"], color="red", linewidth=1.5, label="50 Day MA")
    ax1.set_title("90 Day Price History with Moving Averages")
    ax1.set_ylabel("Price ($)")
    ax1.legend()
    ax1.grid(True)

    # Chart 2 - Volume
    ax2.bar(data.index, data["Volume"], color="green", alpha=0.7)
    ax2.set_title("90 Day Trading Volume")
    ax2.set_ylabel("Volume")
    ax2.grid(True)

    # Print key stats
    print("=" * 40)
    print("DASHBOARD —", ticker)
    print("=" * 40)
    print("Current Price: $", info["currentPrice"])
    print("52 Week High: $", info["fiftyTwoWeekHigh"])
    print("52 Week Low: $", info["fiftyTwoWeekLow"])
    print("Market Cap: $", info["marketCap"])
    print("PE Ratio:", info["trailingPE"])
    print("=" * 40)

    plt.tight_layout()
    plt.show()

# Run your dashboard
ticker = input("Enter stock ticker: ")
stock_dashboard(ticker)
