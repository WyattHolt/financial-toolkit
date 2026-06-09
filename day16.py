import yfinance as yf
import pandas as pd

def calculate_rsi(data, period=14):
    delta = data["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return round(rsi.iloc[-1], 2)

def calculate_macd(data):
    ema12 = data["Close"].ewm(span=12).mean()
    ema26 = data["Close"].ewm(span=26).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9).mean()
    histogram = macd - signal
    return round(macd.iloc[-1], 2), round(signal.iloc[-1], 2), round(histogram.iloc[-1], 2)

def calculate_bollinger_bands(data, period=20):
    ma = data["Close"].rolling(window=period).mean()
    std = data["Close"].rolling(window=period).std()
    upper = ma + (std * 2)
    lower = ma - (std * 2)
    current_price = data["Close"].iloc[-1]
    upper_band = round(upper.iloc[-1], 2)
    lower_band = round(lower.iloc[-1], 2)
    middle_band = round(ma.iloc[-1], 2)
    return upper_band, middle_band, lower_band, round(current_price, 2)

def analyze_stock(ticker):
    print(f"\nFetching data for {ticker}...")
    stock = yf.Ticker(ticker)
    data = stock.history(period="6mo")
    info = stock.info

    # Calculate indicators
    rsi = calculate_rsi(data)
    macd, signal, histogram = calculate_macd(data)
    upper, middle, lower, price = calculate_bollinger_bands(data)

    # Generate signals
    rsi_signal = ""
    if rsi < 30:
        rsi_signal = "OVERSOLD — Potential Buy"
    elif rsi > 70:
        rsi_signal = "OVERBOUGHT — Potential Sell"
    else:
        rsi_signal = "NEUTRAL"

    macd_signal = ""
    if histogram > 0:
        macd_signal = "BULLISH — Upward Momentum"
    else:
        macd_signal = "BEARISH — Downward Momentum"

    bb_signal = ""
    if price < lower:
        bb_signal = "BELOW LOWER BAND — Potential Buy"
    elif price > upper:
        bb_signal = "ABOVE UPPER BAND — Potential Sell"
    else:
        bb_signal = "INSIDE BANDS — Normal Range"

    # Count bullish vs bearish signals
    bullish = sum([
        rsi < 30,
        histogram > 0,
        price < lower
    ])
    bearish = sum([
        rsi > 70,
        histogram < 0,
        price > upper
    ])

    overall = ""
    if bullish > bearish:
        overall = "OVERALL: BULLISH"
    elif bearish > bullish:
        overall = "OVERALL: BEARISH"
    else:
        overall = "OVERALL: MIXED SIGNALS"

    # Display results
    print("=" * 55)
    print(f"  TECHNICAL ANALYSIS — {ticker}")
    print(f"  {info.get('longName', ticker)}")
    print("=" * 55)
    print(f"\nCurrent Price:     ${price}")
    print(f"52 Week High:      ${info.get('fiftyTwoWeekHigh', 'N/A')}")
    print(f"52 Week Low:       ${info.get('fiftyTwoWeekLow', 'N/A')}")

    print(f"\n--- RSI (14) ---")
    print(f"Value:             {rsi}")
    print(f"Signal:            {rsi_signal}")
    print(f"(Under 30 = oversold, Over 70 = overbought)")

    print(f"\n--- MACD ---")
    print(f"MACD:              {macd}")
    print(f"Signal Line:       {signal}")
    print(f"Histogram:         {histogram}")
    print(f"Signal:            {macd_signal}")
    print(f"(Positive histogram = bullish momentum)")

    print(f"\n--- Bollinger Bands ---")
    print(f"Upper Band:        ${upper}")
    print(f"Middle Band:       ${middle}")
    print(f"Lower Band:        ${lower}")
    print(f"Current Price:     ${price}")
    print(f"Signal:            {bb_signal}")
    print(f"(Price outside bands = potential reversal)")

    print(f"\n{'=' * 55}")
    print(f"  {overall}")
    print(f"{'=' * 55}")

def main():
    while True:
        print("\nTECHNICAL ANALYSIS ENGINE")
        print("=" * 55)
        print("1 - Analyze a single stock")
        print("2 - Analyze multiple stocks")
        print("3 - Exit")

        choice = input("\nEnter choice (1-3): ")

        if choice == "1":
            ticker = input("Enter ticker: ").upper()
            analyze_stock(ticker)

        elif choice == "2":
            tickers = input("Enter tickers separated by commas (e.g. AAPL,TSLA,NVDA): ").upper()
            ticker_list = [t.strip() for t in tickers.split(",")]
            for ticker in ticker_list:
                analyze_stock(ticker)

        elif choice == "3":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")

main()