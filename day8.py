import json
import yfinance as yf
import os

# File where portfolio is saved
PORTFOLIO_FILE = "portfolio.json"

def load_portfolio():
    # Load portfolio from file if it exists
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    else:
        # Start with your existing PLTR position
        default = {
            "PLTR": {"shares": 5, "avg_cost": 145.00}
        }
        save_portfolio(default)
        return default

def save_portfolio(portfolio):
    # Save portfolio to file
    with open(PORTFOLIO_FILE, "w") as f:
        json.dump(portfolio, f, indent=4)
    print("Portfolio saved successfully.")

def add_stock(portfolio):
    ticker = input("Enter ticker symbol: ").upper()
    shares = float(input("Enter number of shares: "))
    avg_cost = float(input("Enter average cost per share: $"))
    portfolio[ticker] = {"shares": shares, "avg_cost": avg_cost}
    save_portfolio(portfolio)
    print(ticker, "added to your portfolio.")

def remove_stock(portfolio):
    ticker = input("Enter ticker to remove: ").upper()
    if ticker in portfolio:
        del portfolio[ticker]
        save_portfolio(portfolio)
        print(ticker, "removed from portfolio.")
    else:
        print("Stock not found in portfolio.")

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

def main():
    portfolio = load_portfolio()

    while True:
        print("\nWhat would you like to do?")
        print("1 - View Portfolio")
        print("2 - Add Stock")
        print("3 - Remove Stock")
        print("4 - Exit")

        choice = input("\nEnter choice (1-4): ")

        if choice == "1":
            view_portfolio(portfolio)
        elif choice == "2":
            add_stock(portfolio)
        elif choice == "3":
            remove_stock(portfolio)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()
