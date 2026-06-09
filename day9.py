import json
import yfinance as yf
import matplotlib.pyplot as plt
import os

# Portfolio file
PORTFOLIO_FILE = "portfolio.json"

def load_portfolio():
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    else:
        default = {
            "PLTR": {"shares": 5, "avg_cost": 145.00}
        }
        return default

def view_portfolio(portfolio):
    print("=" * 50)
    print("        MY LIVE PORTFOLIO TRACKER")
    print("=" * 50)

    total_invested = 0
    total_current_value = 0

    for ticker, data in portfolio.items():
        stock = yf.Ticker(ticker)
        info = stock.info
        current_price = info.get("currentPrice", 0)

        shares = data["shares"]
        avg_cost = data["avg_cost"]
        amount_invested = shares * avg_cost
        current_value = shares * current_price
        gain_loss = current_value - amount_invested
        gain_loss_pct = ((current_price - avg_cost) / avg_cost) * 100

        total_invested += amount_invested
        total_current_value += current_value

        print(f"\nStock: {ticker}")
        print(f"Shares Owned: {shares}")
        print(f"Average Cost: ${avg_cost}")
        print(f"Current Price: ${round(current_price, 2)}")
        print(f"Current Value: ${round(current_value, 2)}")
        if gain_loss >= 0:
            print(f"Gain/Loss: +${round(gain_loss, 2)} (+{round(gain_loss_pct, 2)}%)")
        else:
            print(f"Gain/Loss: -${round(abs(gain_loss), 2)} ({round(gain_loss_pct, 2)}%)")

    total_gain_loss = total_current_value - total_invested
    total_gain_loss_pct = ((total_current_value - total_invested) / total_invested) * 100

    print("\n" + "=" * 50)
    print("PORTFOLIO SUMMARY")
    print("=" * 50)
    print(f"Total Invested: ${round(total_invested, 2)}")
    print(f"Total Current Value: ${round(total_current_value, 2)}")
    if total_gain_loss >= 0:
        print(f"Total Gain/Loss: +${round(total_gain_loss, 2)} (+{round(total_gain_loss_pct, 2)}%)")
    else:
        print(f"Total Gain/Loss: -${round(abs(total_gain_loss), 2)} ({round(total_gain_loss_pct, 2)}%)")
    print("=" * 50)

def generate_charts(portfolio):
    print("\nGenerating charts for all stocks...")
    
    for ticker in portfolio.keys():
        stock = yf.Ticker(ticker)
        data = stock.history(period="3mo")

        # Calculate moving averages
        data["MA20"] = data["Close"].rolling(window=20).mean()
        data["MA50"] = data["Close"].rolling(window=50).mean()

        # Create chart
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        fig.suptitle(ticker + " - Portfolio Chart", fontsize=16, fontweight="bold")

        # Price chart
        ax1.plot(data.index, data["Close"], color="blue", linewidth=2, label="Price")
        ax1.plot(data.index, data["MA20"], color="orange", linewidth=1.5, label="20 Day MA")
        ax1.plot(data.index, data["MA50"], color="red", linewidth=1.5, label="50 Day MA")
        ax1.set_title("90 Day Price History")
        ax1.set_ylabel("Price ($)")
        ax1.legend()
        ax1.grid(True)

        # Volume chart
        ax2.bar(data.index, data["Volume"], color="green", alpha=0.7)
        ax2.set_title("90 Day Volume")
        ax2.set_ylabel("Volume")
        ax2.grid(True)

        plt.tight_layout()
        plt.show()

def main():
    portfolio = load_portfolio()

    while True:
        print("\nWhat would you like to do?")
        print("1 - View Live Portfolio")
        print("2 - Generate Stock Charts")
        print("3 - View Portfolio + Charts")
        print("4 - Exit")

        choice = input("\nEnter choice (1-4): ")

        if choice == "1":
            view_portfolio(portfolio)
        elif choice == "2":
            generate_charts(portfolio)
        elif choice == "3":
            view_portfolio(portfolio)
            generate_charts(portfolio)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()
