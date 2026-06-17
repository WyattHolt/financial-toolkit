import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

def get_data(ticker, period="1y"):
    print(f"Fetching data for {ticker}...")
    stock = yf.Ticker(ticker)
    data = stock.history(period=period)
    return data

def prepare_features(data):
    df = data.copy()
    df["Days"] = range(len(df))
    df["MA5"] = df["Close"].rolling(window=5).mean()
    df["MA20"] = df["Close"].rolling(window=20).mean()
    df["Volume_MA"] = df["Volume"].rolling(window=5).mean()
    df = df.dropna()
    return df

def train_model(df):
    features = ["Days", "MA5", "MA20", "Volume_MA"]
    X = df[features]
    y = df["Close"]

    model = LinearRegression()
    model.fit(X, y)

    predictions = model.predict(X)
    df["Predicted"] = predictions

    return model, df

def predict_future(model, df, days_ahead=7):
    last_day = df["Days"].iloc[-1]
    last_ma5 = df["MA5"].iloc[-1]
    last_ma20 = df["MA20"].iloc[-1]
    last_volume_ma = df["Volume_MA"].iloc[-1]

    future_predictions = []
    for i in range(1, days_ahead + 1):
        future_day = last_day + i
        future_features = [[future_day, last_ma5, last_ma20, last_volume_ma]]
        pred = model.predict(future_features)[0]
        future_predictions.append(round(pred, 2))

    return future_predictions

def calculate_accuracy(df):
    actual = df["Close"].values
    predicted = df["Predicted"].values
    errors = np.abs(actual - predicted)
    avg_error = round(np.mean(errors), 2)
    avg_error_pct = round((avg_error / np.mean(actual)) * 100, 2)
    return avg_error, avg_error_pct

def plot_prediction(ticker, df, future_predictions):
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    ax.plot(df.index, df["Close"], color="#00d4ff", linewidth=2, label="Actual Price")
    ax.plot(df.index, df["Predicted"], color="#888888", linewidth=1.5,
            linestyle="--", label="Model Fit", alpha=0.7)

    last_date = df.index[-1]
    future_dates = [last_date + timedelta(days=i) for i in range(1, len(future_predictions) + 1)]

    color = "#00ff88" if future_predictions[-1] >= df["Close"].iloc[-1] else "#ff4444"
    ax.plot(future_dates, future_predictions, color=color, linewidth=2,
            marker="o", label="Predicted Future")

    ax.axvline(x=last_date, color="#ffaa00", linestyle=":", linewidth=1.5, label="Today")

    ax.set_title(ticker + " - Price Prediction Model", color="#00d4ff", fontsize=14)
    ax.set_ylabel("Price ($)", color="#888888")
    ax.tick_params(colors="#888888")
    ax.legend(facecolor="#0f3460", labelcolor="#ffffff")
    ax.grid(True, alpha=0.3)
    for spine in ax.spines.values():
        spine.set_color("#0f3460")

    plt.tight_layout()
    plt.show()

def run_prediction(ticker, days_ahead=7):
    print("\n" + "=" * 55)
    print(f"  PRICE PREDICTION MODEL - {ticker}")
    print("=" * 55)

    data = get_data(ticker)
    df = prepare_features(data)
    model, df = train_model(df)

    avg_error, avg_error_pct = calculate_accuracy(df)
    current_price = df["Close"].iloc[-1]
    future_predictions = predict_future(model, df, days_ahead)

    print(f"\nCurrent Price:        ${round(current_price, 2)}")
    print(f"Model Avg Error:      ${avg_error} ({avg_error_pct}%)")
    print(f"\n{days_ahead} Day Price Forecast:")
    print("-" * 40)

    for i, pred in enumerate(future_predictions):
        change = round(((pred - current_price) / current_price) * 100, 2)
        sign = "+" if change >= 0 else ""
        print(f"Day {i+1}: ${pred} ({sign}{change}%)")

    final_change = round(((future_predictions[-1] - current_price) / current_price) * 100, 2)
    final_sign = "+" if final_change >= 0 else ""

    print("-" * 40)
    print(f"\n{days_ahead} Day Outlook: {final_sign}{final_change}%")

    if final_change > 2:
        outlook = "Model suggests modest upward trend"
    elif final_change < -2:
        outlook = "Model suggests modest downward trend"
    else:
        outlook = "Model suggests relatively flat movement"

    print(f"Interpretation: {outlook}")

    print("\nIMPORTANT: This is a simple linear model for educational purposes.")
    print("Real markets are influenced by countless unpredictable factors.")
    print("Never make investment decisions based solely on this model.")

    plot_prediction(ticker, df, future_predictions)

def main():
    while True:
        print("\nML PRICE PREDICTION ENGINE")
        print("=" * 55)
        ticker = input("Enter ticker (or 'exit'): ").upper()
        if ticker == "EXIT":
            break

        days = input("Days to predict ahead (default 7): ")
        days = int(days) if days else 7

        run_prediction(ticker, days)

main()