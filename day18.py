import yfinance as yf
import pandas as pd
import json
import os
import time
from datetime import datetime

PORTFOLIO_FILE = "portfolio.json"
ALERTS_FILE = "alerts.json"

def load_portfolio():
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    return {"PLTR": {"shares": 5, "avg_cost": 145.00}}

def load_alerts():
    if os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, "r") as f:
            return json.load(f)
    return []

def save_alerts(alerts):
    with open(ALERTS_FILE, "w") as f:
        json.dump(alerts, f, indent=4)
    print("Alert saved successfully.")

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

def check_alerts(alerts):
    if not alerts:
        print("\nNo alerts set.")
        return

    print("\n" + "=" * 55)
    print("  CHECKING ALERTS —", datetime.now().strftime("%I:%M:%S %p"))
    print("=" * 55)

    triggered = []

    for alert in alerts:
        ticker = alert["ticker"]
        alert_type = alert["type"]
        print(f"\nChecking {ticker} — {alert_type}...")

        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            history = stock.history(period="3mo")
            current_price = info.get("currentPrice", 0)

            if alert_type == "PRICE_ABOVE":
                target = alert["target"]
                if current_price >= target:
                    triggered.append({
                        "ticker": ticker,
                        "message": f"🚨 {ticker} is ABOVE your target of ${target} — Current: ${current_price}"
                    })

            elif alert_type == "PRICE_BELOW":
                target = alert["target"]
                if current_price <= target:
                    triggered.append({
                        "ticker": ticker,
                        "message": f"🚨 {ticker} is BELOW your target of ${target} — Current: ${current_price}"
                    })

            elif alert_type == "RSI_OVERSOLD":
                rsi = calculate_rsi(history)
                if rsi < 30:
                    triggered.append({
                        "ticker": ticker,
                        "message": f"🚨 {ticker} RSI is OVERSOLD at {rsi} — Potential buy opportunity"
                    })

            elif alert_type == "RSI_OVERBOUGHT":
                rsi = calculate_rsi(history)
                if rsi > 70:
                    triggered.append({
                        "ticker": ticker,
                        "message": f"🚨 {ticker} RSI is OVERBOUGHT at {rsi} — Potential sell signal"
                    })

            elif alert_type == "MACD_BULLISH":
                histogram = calculate_macd_histogram(history)
                if histogram > 0:
                    triggered.append({
                        "ticker": ticker,
                        "message": f"🚨 {ticker} MACD is BULLISH — Histogram: {histogram}"
                    })

            elif alert_type == "MACD_BEARISH":
                histogram = calculate_macd_histogram(history)
                if histogram < 0:
                    triggered.append({
                        "ticker": ticker,
                        "message": f"🚨 {ticker} MACD is BEARISH — Histogram: {histogram}"
                    })

        except Exception as e:
            print(f"Error checking {ticker}: {e}")

    # Display results
    print("\n" + "=" * 55)
    if triggered:
        print(f"  {len(triggered)} ALERT(S) TRIGGERED")
        print("=" * 55)
        for alert in triggered:
            print(f"\n{alert['message']}")
    else:
        print("  NO ALERTS TRIGGERED — All clear")
    print("=" * 55)

def add_alert(alerts):
    print("\nADD NEW ALERT")
    print("=" * 55)
    ticker = input("Enter ticker symbol: ").upper()

    print("\nAlert types:")
    print("1 - Price goes ABOVE a target")
    print("2 - Price goes BELOW a target")
    print("3 - RSI becomes OVERSOLD (under 30)")
    print("4 - RSI becomes OVERBOUGHT (over 70)")
    print("5 - MACD turns BULLISH")
    print("6 - MACD turns BEARISH")

    choice = input("\nChoose alert type (1-6): ")

    alert = {"ticker": ticker}

    if choice == "1":
        target = float(input("Alert when price goes ABOVE $: "))
        alert["type"] = "PRICE_ABOVE"
        alert["target"] = target
    elif choice == "2":
        target = float(input("Alert when price goes BELOW $: "))
        alert["type"] = "PRICE_BELOW"
        alert["target"] = target
    elif choice == "3":
        alert["type"] = "RSI_OVERSOLD"
    elif choice == "4":
        alert["type"] = "RSI_OVERBOUGHT"
    elif choice == "5":
        alert["type"] = "MACD_BULLISH"
    elif choice == "6":
        alert["type"] = "MACD_BEARISH"
    else:
        print("Invalid choice.")
        return

    alerts.append(alert)
    save_alerts(alerts)
    print(f"\nAlert set for {ticker} — {alert['type']}")

def view_alerts(alerts):
    if not alerts:
        print("\nNo alerts set.")
        return
    print("\n" + "=" * 55)
    print("  YOUR ALERTS")
    print("=" * 55)
    for i, alert in enumerate(alerts):
        target = f"— Target: ${alert['target']}" if "target" in alert else ""
        print(f"{i+1}. {alert['ticker']} — {alert['type']} {target}")

def remove_alert(alerts):
    view_alerts(alerts)
    if not alerts:
        return
    try:
        idx = int(input("\nEnter alert number to remove: ")) - 1
        removed = alerts.pop(idx)
        save_alerts(alerts)
        print(f"Removed alert: {removed['ticker']} — {removed['type']}")
    except:
        print("Invalid selection.")

def monitor_alerts(alerts):
    if not alerts:
        print("\nNo alerts to monitor. Add some alerts first.")
        return
    interval = input("Check every how many minutes? (e.g. 5): ")
    try:
        interval = int(interval) * 60
    except:
        interval = 300

    print(f"\nMonitoring {len(alerts)} alerts. Press Ctrl+C to stop.")
    while True:
        check_alerts(alerts)
        print(f"\nNext check in {interval//60} minutes...")
        time.sleep(interval)

def main():
    alerts = load_alerts()

    while True:
        print("\nALERT SYSTEM")
        print("=" * 55)
        print("1 - Check alerts now")
        print("2 - Add new alert")
        print("3 - View all alerts")
        print("4 - Remove an alert")
        print("5 - Start auto monitoring")
        print("6 - Exit")

        choice = input("\nEnter choice (1-6): ")

        if choice == "1":
            check_alerts(alerts)
        elif choice == "2":
            add_alert(alerts)
            alerts = load_alerts()
        elif choice == "3":
            view_alerts(alerts)
        elif choice == "4":
            remove_alert(alerts)
            alerts = load_alerts()
        elif choice == "5":
            monitor_alerts(alerts)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()