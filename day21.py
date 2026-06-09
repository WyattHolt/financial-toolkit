import yfinance as yf
import pandas as pd
import os
import json
from datetime import datetime

def calculate_rsi(data, period=14):
    delta = data["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return round(rsi.iloc[-1], 2)

def calculate_macd_histogram(data):
    ema12 = data["Close"].ewm(span=12).mean()
    ema26 = data["Close"].ewm(span=26).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9).mean()
    histogram = macd - signal
    return round(histogram.iloc[-1], 2)

def calculate_bb_position(data, period=20):
    ma = data["Close"].rolling(window=period).mean()
    std = data["Close"].rolling(window=period).std()
    upper = ma + (std * 2)
    lower = ma - (std * 2)
    price = data["Close"].iloc[-1]
    if price < lower.iloc[-1]:
        return "Below lower band - oversold"
    elif price > upper.iloc[-1]:
        return "Above upper band - overbought"
    return "Inside bands - normal range"

def get_stock_data(ticker):
    print(f"Fetching live data for {ticker}...")
    stock = yf.Ticker(ticker)
    info = stock.info
    history = stock.history(period="6mo")
    current_price = info.get("currentPrice", 0)
    pe_ratio = info.get("trailingPE", "N/A")
    market_cap = info.get("marketCap", 0)
    week_high = info.get("fiftyTwoWeekHigh", 0)
    week_low = info.get("fiftyTwoWeekLow", 0)
    company_name = info.get("longName", ticker)
    sector = info.get("sector", "N/A")
    rsi = calculate_rsi(history)
    macd = calculate_macd_histogram(history)
    bb = calculate_bb_position(history)
    price_change_1m = round(((current_price - history["Close"].iloc[-22]) / history["Close"].iloc[-22]) * 100, 2)
    price_change_3m = round(((current_price - history["Close"].iloc[0]) / history["Close"].iloc[0]) * 100, 2)
    return {
        "ticker": ticker,
        "company_name": company_name,
        "sector": sector,
        "current_price": current_price,
        "pe_ratio": pe_ratio,
        "market_cap": market_cap,
        "week_high": week_high,
        "week_low": week_low,
        "rsi": rsi,
        "macd": macd,
        "bb_position": bb,
        "price_change_1m": price_change_1m,
        "price_change_3m": price_change_3m
    }

def generate_analysis(stock_data):
    rsi = stock_data["rsi"]
    macd = stock_data["macd"]
    bb = stock_data["bb_position"]
    price_1m = stock_data["price_change_1m"]
    price_3m = stock_data["price_change_3m"]
    pe = stock_data["pe_ratio"]
    ticker = stock_data["ticker"]
    name = stock_data["company_name"]
    price = stock_data["current_price"]
    week_high = stock_data["week_high"]
    week_low = stock_data["week_low"]

    if rsi < 30:
        rsi_text = "RSI at " + str(rsi) + " indicates the stock is oversold. Potential buying opportunity."
        rsi_sentiment = "bullish"
    elif rsi > 70:
        rsi_text = "RSI at " + str(rsi) + " indicates the stock is overbought. Pullback may be coming."
        rsi_sentiment = "bearish"
    else:
        rsi_text = "RSI at " + str(rsi) + " is neutral. No extreme pressure detected."
        rsi_sentiment = "neutral"

    if macd > 0:
        macd_text = "MACD histogram positive at " + str(macd) + ". Upward momentum building."
        macd_sentiment = "bullish"
    else:
        macd_text = "MACD histogram negative at " + str(macd) + ". Downward momentum present."
        macd_sentiment = "bearish"

    if "Below" in bb:
        bb_text = "Price below lower Bollinger Band. Stock may be oversold and due for a bounce."
        bb_sentiment = "bullish"
    elif "Above" in bb:
        bb_text = "Price above upper Bollinger Band. Stock may be overbought and due for a pullback."
        bb_sentiment = "bearish"
    else:
        bb_text = "Price inside Bollinger Bands. Normal volatility range."
        bb_sentiment = "neutral"

    if price_1m > 5:
        momentum_text = "Strong positive momentum with " + str(price_1m) + "% gain over the last month."
    elif price_1m < -5:
        momentum_text = "Negative momentum with " + str(price_1m) + "% decline over the last month."
    else:
        momentum_text = "Price relatively stable with " + str(price_1m) + "% change over the last month."

    if pe == "N/A" or pe == 0:
        pe_text = "PE ratio data unavailable."
    elif pe < 15:
        pe_text = "PE ratio of " + str(pe) + " suggests the stock may be undervalued."
    elif pe > 40:
        pe_text = "PE ratio of " + str(pe) + " is elevated. Investors pricing in significant growth."
    else:
        pe_text = "PE ratio of " + str(pe) + " is within a reasonable range."

    if week_high != week_low:
        week_range_pct = round(((price - week_low) / (week_high - week_low)) * 100, 1)
    else:
        week_range_pct = 50

    if week_range_pct < 25:
        week_text = "Trading near 52 week low at the " + str(week_range_pct) + "th percentile of yearly range."
    elif week_range_pct > 75:
        week_text = "Trading near 52 week high at the " + str(week_range_pct) + "th percentile of yearly range."
    else:
        week_text = "Trading in the middle of its 52 week range at the " + str(week_range_pct) + "th percentile."

    sentiments = [rsi_sentiment, macd_sentiment, bb_sentiment]
    bullish_count = sentiments.count("bullish")
    bearish_count = sentiments.count("bearish")

    if bullish_count > bearish_count:
        overall = "BULLISH"
        overall_text = "Majority of indicators pointing bullish. May represent a buying opportunity. Always do your own research."
    elif bearish_count > bullish_count:
        overall = "BEARISH"
        overall_text = "Majority of indicators pointing bearish. Exercise caution and watch for confirmation."
    else:
        overall = "NEUTRAL / MIXED"
        overall_text = "Mixed signals. Wait for clearer confirmation before acting."

    if rsi < 30:
        watch_text = "Watch for RSI to recover above 30 as confirmation of reversal."
    elif rsi > 70:
        watch_text = "Watch for RSI to cool below 70 before adding exposure."
    else:
        watch_text = "Watch for a MACD crossover as the next directional signal."

    if price_1m > 0:
        strength1 = "Positive momentum over last month"
    else:
        strength1 = "Potential value opportunity after recent decline"

    if week_range_pct > 75:
        strength2 = "Trading near yearly highs shows sustained investor confidence"
    elif week_range_pct < 50:
        strength2 = "Room to run toward 52 week highs"
    else:
        strength2 = "Stable mid range trading position"

    if rsi < 30:
        strength3 = "Oversold conditions historically present buying opportunities"
    elif macd > 0:
        strength3 = "Bullish MACD momentum supports upside"
    else:
        strength3 = "Consolidating - potential for breakout"

    if rsi > 70:
        risk1 = "Overbought RSI suggests potential pullback ahead"
    elif rsi < 40:
        risk1 = "Watch for RSI deterioration if price continues lower"
    else:
        risk1 = "Monitor RSI for overbought conditions on any rally"

    if price_1m < 0:
        risk2 = "Negative price momentum over last month warrants caution"
    elif pe != "N/A" and pe != 0 and pe > 40:
        risk2 = "High valuation leaves little room for disappointment"
    else:
        risk2 = "Market volatility could impact near term price action"

    report = """
RESEARCH REPORT - """ + name + """ (""" + ticker + """)
Generated: """ + datetime.now().strftime('%B %d, %Y at %I:%M %p') + """
=======================================================

COMPANY OVERVIEW
""" + name + """ is trading at $""" + str(price) + """, with a 52 week range
of $""" + str(week_low) + """ to $""" + str(week_high) + """. """ + week_text + """ """ + pe_text + """

PRICE MOMENTUM
""" + momentum_text + """ Over 3 months the stock has moved """ + str(price_3m) + """%.

TECHNICAL ANALYSIS
RSI:             """ + rsi_text + """
MACD:            """ + macd_text + """
Bollinger Bands: """ + bb_text + """

KEY STRENGTHS
- """ + strength1 + """
- """ + strength2 + """
- """ + strength3 + """

KEY RISKS
- """ + risk1 + """
- """ + risk2 + """
- General market conditions could override technical signals

OVERALL SENTIMENT: """ + overall + """
""" + overall_text + """

WHAT TO WATCH NEXT 30 DAYS
""" + watch_text + """

=======================================================
DISCLAIMER: Automated analysis for educational purposes only.
Not financial advice. Always do your own research.
=======================================================
"""
    return report

def analyze_stock(ticker):
    print("\n" + "=" * 55)
    print("  STOCK ANALYSIS - " + ticker)
    print("=" * 55)
    stock_data = get_stock_data(ticker)
    report = generate_analysis(stock_data)
    print(report)

def main():
    while True:
        print("\nSTOCK ANALYSIS ENGINE")
        print("=" * 55)
        print("1 - Analyze a single stock")
        print("2 - Analyze multiple stocks")
        print("3 - Analyze my portfolio")
        print("4 - Exit")

        choice = input("\nEnter choice (1-4): ")

        if choice == "1":
            ticker = input("Enter ticker: ").upper()
            analyze_stock(ticker)

        elif choice == "2":
            tickers = input("Enter tickers separated by commas: ").upper()
            ticker_list = [t.strip() for t in tickers.split(",")]
            for ticker in ticker_list:
                analyze_stock(ticker)

        elif choice == "3":
            if os.path.exists("portfolio.json"):
                with open("portfolio.json", "r") as f:
                    portfolio = json.load(f)
                for ticker in portfolio.keys():
                    analyze_stock(ticker)
            else:
                print("No portfolio file found.")

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")

main()