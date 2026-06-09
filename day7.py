import yfinance as yf

# Your real portfolio
portfolio = {
    "PLTR": {"shares": 5, "avg_cost": 29}
    portfolio = {
    "PLTR": {"shares": 5, "avg_cost": 145.00},
    "VOO": {"shares": 2, "avg_cost": 500.00},
    "AAPL": {"shares": 3, "avg_cost": 180.00}
}
}

def portfolio_tracker():
    print("=" * 50)
    print("        MY LIVE PORTFOLIO TRACKER")
    print("=" * 50)

    total_invested = 0
    total_current_value = 0

    for ticker, data in portfolio.items():
        # Fetch live price
        stock = yf.Ticker(ticker)
        info = stock.info
        current_price = info.get("currentPrice", 0)

        # Calculate values
        shares = data["shares"]
        avg_cost = data["avg_cost"]
        amount_invested = shares * avg_cost
        current_value = shares * current_price
        gain_loss = current_value - amount_invested
        gain_loss_pct = ((current_price - avg_cost) / avg_cost) * 100

        # Add to totals
        total_invested += amount_invested
        total_current_value += current_value

        # Print individual stock
        print(f"\nStock: {ticker}")
        print(f"Shares Owned: {shares}")
        print(f"Average Cost: ${avg_cost}")
        print(f"Current Price: ${round(current_price, 2)}")
        print(f"Amount Invested: ${round(amount_invested, 2)}")
        print(f"Current Value: ${round(current_value, 2)}")
        if gain_loss >= 0:
            print(f"Gain/Loss: +${round(gain_loss, 2)} (+{round(gain_loss_pct, 2)}%)")
        else:
            print(f"Gain/Loss: -${round(abs(gain_loss), 2)} ({round(gain_loss_pct, 2)}%)")

    # Print portfolio summary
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

portfolio_tracker()