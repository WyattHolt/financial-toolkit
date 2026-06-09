import yfinance as yf
import json
import os
from datetime import datetime

def get_stock_news(ticker, num_articles=5):
    try:
        stock = yf.Ticker(ticker)
        news = stock.news[:num_articles]
        return news
    except:
        return []

def display_news(news, source):
    if not news:
        print(f"\nNo news found for {source}")
        return

    print("\n" + "=" * 55)
    print(f"  LATEST NEWS - {source}")
    print("=" * 55)

    for i, article in enumerate(news):
        title = article.get("title", "No title")
        publisher = article.get("publisher", "Unknown")
        link = article.get("link", "")
        timestamp = article.get("providerPublishTime", 0)

        if timestamp:
            date = datetime.fromtimestamp(timestamp).strftime("%B %d, %Y at %I:%M %p")
        else:
            date = "Date unknown"

        print(f"\n{i+1}. {title}")
        print(f"   Source:    {publisher}")
        print(f"   Published: {date}")
        print(f"   Link:      {link}")
        print("-" * 55)

def portfolio_news():
    if not os.path.exists("portfolio.json"):
        print("\nNo portfolio found.")
        return

    with open("portfolio.json", "r") as f:
        portfolio = json.load(f)

    print("\nFetching news for all portfolio stocks...")
    for ticker in portfolio.keys():
        news = get_stock_news(ticker, 3)
        display_news(news, ticker)

def crypto_news():
    crypto_tickers = ["BTC-USD", "ETH-USD", "SOL-USD"]
    print("\nFetching crypto news...")
    for ticker in crypto_tickers:
        news = get_stock_news(ticker, 3)
        display_news(news, ticker.replace("-USD", ""))

def market_news():
    market_tickers = ["SPY", "QQQ", "DIA"]
    names = {"SPY": "S&P 500", "QQQ": "NASDAQ", "DIA": "DOW JONES"}
    print("\nFetching market news...")
    for ticker in market_tickers:
        news = get_stock_news(ticker, 3)
        display_news(news, names.get(ticker, ticker))

def custom_news():
    ticker = input("Enter ticker or search term: ").upper()
    num = input("How many articles? (default 5): ")
    num = int(num) if num else 5
    news = get_stock_news(ticker, num)
    display_news(news, ticker)

def watchlist_news():
    watchlist = ["AAPL", "NVDA", "MSFT", "TSLA", "GOOGL"]
    print("\nFetching watchlist news...")
    for ticker in watchlist:
        news = get_stock_news(ticker, 2)
        display_news(news, ticker)

def save_news_digest():
    print("\nGenerating your daily news digest...")
    digest = []

    if os.path.exists("portfolio.json"):
        with open("portfolio.json", "r") as f:
            portfolio = json.load(f)
        for ticker in portfolio.keys():
            news = get_stock_news(ticker, 2)
            for article in news:
                digest.append({
                    "ticker": ticker,
                    "title": article.get("title", ""),
                    "publisher": article.get("publisher", ""),
                    "link": article.get("link", "")
                })

    filename = "digest_" + datetime.now().strftime("%Y%m%d") + ".json"
    with open(filename, "w") as f:
        json.dump(digest, f, indent=4)

    print(f"Digest saved to {filename}")
    print(f"Total articles saved: {len(digest)}")

def main():
    while True:
        print("\nFINANCIAL NEWS AGGREGATOR")
        print("=" * 55)
        print("1 - My portfolio news")
        print("2 - Crypto news")
        print("3 - Market news (S&P 500, NASDAQ, DOW)")
        print("4 - Watchlist news (AAPL, NVDA, MSFT, TSLA, GOOGL)")
        print("5 - Custom ticker news")
        print("6 - Save daily digest to file")
        print("7 - Exit")

        choice = input("\nEnter choice (1-7): ")

        if choice == "1":
            portfolio_news()
        elif choice == "2":
            crypto_news()
        elif choice == "3":
            market_news()
        elif choice == "4":
            watchlist_news()
        elif choice == "5":
            custom_news()
        elif choice == "6":
            save_news_digest()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()