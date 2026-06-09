import matplotlib.pyplot as plt
import yfinance as yf

# Fetch real live historical data
ticker = input("Enter a stock ticker: ")
stock = yf.Ticker(ticker)

# Get last 30 days of real price data
data = stock.history(period="1mo")

# Create the chart
plt.figure(figsize=(12, 6))
plt.plot(data.index, data["Close"], color="blue", linewidth=2)

# Labels and title
plt.title(ticker + " - Last 30 Days")
plt.xlabel("Date")
plt.ylabel("Price ($)")
plt.grid(True)
plt.tight_layout()

# Show the chart
plt.show()