import yfinance as yf

def analyze_stock(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    
    print("=" * 40)
    print("Company:", info['longName'])
    print("Current Price: $", info['currentPrice'])
    print("Market Cap: $", info['marketCap'])
    print("52 Week High: $", info['fiftyTwoWeekHigh'])
    print("52 Week Low: $", info['fiftyTwoWeekLow'])
    print("PE Ratio:", info['trailingPE'])
    print("=" * 40)

# Your personal watchlist
watchlist = ["AAPL", "GOOGL", "TSLA", "MSFT"]

print("\n   LIVE MARKET WATCHLIST")
for ticker in watchlist:
    analyze_stock(ticker)
    # Add your own stock
print("\nLook up any stock:")
custom = input("Enter a ticker symbol: ")
analyze_stock(custom)
