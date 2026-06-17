from flask import Flask, jsonify
import yfinance as yf
import json
import os
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta

app = Flask(__name__)
PORTFOLIO_FILE = "portfolio.json"
CRYPTO_FILE = "crypto.json"

def load_portfolio():
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    return {"PLTR": {"shares": 5, "avg_cost": 145.00}}

def load_crypto():
    if os.path.exists(CRYPTO_FILE):
        with open(CRYPTO_FILE, "r") as f:
            return json.load(f)
    return {}

def get_current_price(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        price = info.get("currentPrice", 0)
        if price == 0:
            history = stock.history(period="1d")
            if len(history) > 0:
                price = round(history["Close"].iloc[-1], 2)
        return price
    except:
        return 0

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

def predict_price(ticker, days_ahead=7):
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period="1y")
        df = data.copy()
        df["Days"] = range(len(df))
        df["MA5"] = df["Close"].rolling(window=5).mean()
        df["MA20"] = df["Close"].rolling(window=20).mean()
        df["Volume_MA"] = df["Volume"].rolling(window=5).mean()
        df = df.dropna()

        features = ["Days", "MA5", "MA20", "Volume_MA"]
        X = df[features]
        y = df["Close"]

        model = LinearRegression()
        model.fit(X, y)

        last_day = df["Days"].iloc[-1]
        last_ma5 = df["MA5"].iloc[-1]
        last_ma20 = df["MA20"].iloc[-1]
        last_volume_ma = df["Volume_MA"].iloc[-1]
        current_price = df["Close"].iloc[-1]

        future_day = last_day + days_ahead
        future_features = [[future_day, last_ma5, last_ma20, last_volume_ma]]
        predicted_price = round(model.predict(future_features)[0], 2)

        change_pct = round(((predicted_price - current_price) / current_price) * 100, 2)

        if change_pct > 2:
            outlook = "Modest upward trend predicted"
            color = "#00ff88"
        elif change_pct < -2:
            outlook = "Modest downward trend predicted"
            color = "#ff4444"
        else:
            outlook = "Relatively flat movement predicted"
            color = "#888888"

        return {
            "current_price": round(current_price, 2),
            "predicted_price": predicted_price,
            "change_pct": change_pct,
            "outlook": outlook,
            "color": color,
            "days_ahead": days_ahead
        }
    except Exception as e:
        return {
            "current_price": 0,
            "predicted_price": 0,
            "change_pct": 0,
            "outlook": "Unable to generate prediction",
            "color": "#888888",
            "days_ahead": days_ahead
        }

def generate_analysis(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    history = stock.history(period="6mo")
    current_price = get_current_price(ticker)
    pe_ratio = info.get("trailingPE", "N/A")
    week_high = info.get("fiftyTwoWeekHigh", 0)
    week_low = info.get("fiftyTwoWeekLow", 0)
    company_name = info.get("longName", ticker)
    rsi = calculate_rsi(history)
    macd = calculate_macd_histogram(history)
    bb = calculate_bb_position(history)
    price_change_1m = round(((current_price - history["Close"].iloc[-22]) / history["Close"].iloc[-22]) * 100, 2)
    price_change_3m = round(((current_price - history["Close"].iloc[0]) / history["Close"].iloc[0]) * 100, 2)

    if rsi < 30:
        rsi_text = "RSI " + str(rsi) + " - Oversold. Potential buy."
        rsi_color = "#00ff88"
        rsi_sentiment = "bullish"
    elif rsi > 70:
        rsi_text = "RSI " + str(rsi) + " - Overbought. Pullback possible."
        rsi_color = "#ff4444"
        rsi_sentiment = "bearish"
    else:
        rsi_text = "RSI " + str(rsi) + " - Neutral."
        rsi_color = "#888888"
        rsi_sentiment = "neutral"

    if macd > 0:
        macd_text = "MACD " + str(macd) + " - Bullish momentum."
        macd_color = "#00ff88"
        macd_sentiment = "bullish"
    else:
        macd_text = "MACD " + str(macd) + " - Bearish momentum."
        macd_color = "#ff4444"
        macd_sentiment = "bearish"

    if "Below" in bb:
        bb_text = "BB - Below lower band. Oversold."
        bb_color = "#00ff88"
        bb_sentiment = "bullish"
    elif "Above" in bb:
        bb_text = "BB - Above upper band. Overbought."
        bb_color = "#ff4444"
        bb_sentiment = "bearish"
    else:
        bb_text = "BB - Inside bands. Normal."
        bb_color = "#888888"
        bb_sentiment = "neutral"

    sentiments = [rsi_sentiment, macd_sentiment, bb_sentiment]
    bullish_count = sentiments.count("bullish")
    bearish_count = sentiments.count("bearish")

    if bullish_count > bearish_count:
        overall = "BULLISH"
        overall_color = "#00ff88"
    elif bearish_count > bullish_count:
        overall = "BEARISH"
        overall_color = "#ff4444"
    else:
        overall = "NEUTRAL"
        overall_color = "#888888"

    if week_high != week_low:
        week_range_pct = round(((current_price - week_low) / (week_high - week_low)) * 100, 1)
    else:
        week_range_pct = 50

    if pe_ratio != "N/A" and pe_ratio != 0:
        pe_text = "PE " + str(round(pe_ratio, 2))
    else:
        pe_text = "PE N/A"

    prediction = predict_price(ticker, 7)

    return {
        "ticker": ticker,
        "company_name": company_name,
        "current_price": current_price,
        "week_high": week_high,
        "week_low": week_low,
        "week_range_pct": week_range_pct,
        "price_change_1m": price_change_1m,
        "price_change_3m": price_change_3m,
        "rsi_text": rsi_text,
        "rsi_color": rsi_color,
        "macd_text": macd_text,
        "macd_color": macd_color,
        "bb_text": bb_text,
        "bb_color": bb_color,
        "overall": overall,
        "overall_color": overall_color,
        "pe_text": pe_text,
        "prediction": prediction
    }

def get_news(ticker):
    try:
        stock = yf.Ticker(ticker)
        news = stock.news[:3]
        news_html = ""
        for article in news:
            title = article.get("title", "No title")
            link = article.get("link", "#")
            publisher = article.get("publisher", "Unknown")
            news_html += """
            <div style="border-bottom:1px solid #0f3460;padding:8px 0;">
                <a href='""" + link + """' target="_blank"
                style="color:#00d4ff;text-decoration:none;font-size:0.85em;">""" + title + """</a>
                <div style="color:#888;font-size:0.75em;margin-top:3px;">""" + publisher + """</div>
            </div>"""
        return news_html
    except:
        return "<div style='color:#888;'>No news available</div>"

@app.route("/")
def dashboard():
    portfolio = load_portfolio()
    crypto = load_crypto()
    stock_rows = ""
    crypto_rows = ""
    total_invested = 0
    total_value = 0
    crypto_invested = 0
    crypto_value = 0
    last_updated = datetime.now().strftime("%B %d, %Y at %I:%M:%S %p")

    for ticker, data in portfolio.items():
        current_price = get_current_price(ticker)
        shares = data["shares"]
        avg_cost = data["avg_cost"]
        invested = round(shares * avg_cost, 2)
        value = round(shares * current_price, 2)
        gain = round(value - invested, 2)
        pct = round(((current_price - avg_cost) / avg_cost) * 100, 2) if avg_cost > 0 else 0
        total_invested += invested
        total_value += value
        gain_color = "#00ff88" if gain >= 0 else "#ff4444"
        gain_sign = "+" if gain >= 0 else ""
        news_html = get_news(ticker)

        stock_rows += """
        <div class="card">
            <div class="ticker">""" + ticker + """</div>
            <div class="price">$""" + str(current_price) + """</div>
            <div class="row"><span>Shares</span><span>""" + str(shares) + """</span></div>
            <div class="row"><span>Avg Cost</span><span>$""" + str(avg_cost) + """</span></div>
            <div class="row"><span>Invested</span><span>$""" + str(invested) + """</span></div>
            <div class="row"><span>Value</span><span>$""" + str(value) + """</span></div>
            <div style="color:""" + gain_color + """;font-size:1.2em;font-weight:bold;margin:10px 0;">
                """ + gain_sign + """$""" + str(gain) + """ (""" + gain_sign + str(pct) + """%)
            </div>
            <button class="analyze-btn" onclick="analyzeStock('""" + ticker + """')">
                Generate Analysis + Prediction
            </button>
            <div id="analysis-""" + ticker + """"
            style="display:none;background:#0f3460;border-radius:8px;padding:15px;margin-top:10px;">
                <div id="analysis-content-""" + ticker + """" style="color:#fff;font-size:0.85em;">
                    Loading...
                </div>
            </div>
            <div style="margin-top:15px;border-top:2px solid #0f3460;padding-top:15px;">
                <div style="color:#00d4ff;font-weight:bold;margin-bottom:8px;">Latest News</div>
                """ + news_html + """
            </div>
        </div>"""

    for ticker, data in crypto.items():
        current_price = get_current_price(ticker)
        amount = data["amount"]
        avg_cost = data["avg_cost"]
        invested = round(amount * avg_cost, 2)
        value = round(amount * current_price, 2)
        gain = round(value - invested, 2)
        pct = round(((current_price - avg_cost) / avg_cost) * 100, 2) if avg_cost > 0 else 0
        crypto_invested += invested
        crypto_value += value
        gain_color = "#00ff88" if gain >= 0 else "#ff4444"
        gain_sign = "+" if gain >= 0 else ""
        news_html = get_news(ticker)

        crypto_rows += """
        <div class="card" style="border-color:#f7931a;">
            <div style="font-size:0.75em;color:#f7931a;font-weight:bold;margin-bottom:5px;">CRYPTO</div>
            <div class="ticker" style="color:#f7931a;">""" + ticker.replace("-USD", "") + """</div>
            <div class="price">$""" + str(round(current_price, 2)) + """</div>
            <div class="row"><span>Amount</span><span>""" + str(amount) + """</span></div>
            <div class="row"><span>Avg Cost</span><span>$""" + str(avg_cost) + """</span></div>
            <div class="row"><span>Invested</span><span>$""" + str(invested) + """</span></div>
            <div class="row"><span>Value</span><span>$""" + str(value) + """</span></div>
            <div style="color:""" + gain_color + """;font-size:1.2em;font-weight:bold;margin:10px 0;">
                """ + gain_sign + """$""" + str(gain) + """ (""" + gain_sign + str(pct) + """%)
            </div>
            <div style="margin-top:15px;border-top:2px solid #0f3460;padding-top:15px;">
                <div style="color:#f7931a;font-weight:bold;margin-bottom:8px;">Latest News</div>
                """ + news_html + """
            </div>
        </div>"""

    total_gain = round(total_value - total_invested, 2)
    total_pct = round(((total_value - total_invested) / total_invested) * 100, 2) if total_invested > 0 else 0
    total_color = "#00ff88" if total_gain >= 0 else "#ff4444"
    total_sign = "+" if total_gain >= 0 else ""

    crypto_gain = round(crypto_value - crypto_invested, 2)
    crypto_pct = round(((crypto_value - crypto_invested) / crypto_invested) * 100, 2) if crypto_invested > 0 else 0
    crypto_gain_color = "#00ff88" if crypto_gain >= 0 else "#ff4444"
    crypto_gain_sign = "+" if crypto_gain >= 0 else ""

    combined_value = round(total_value + crypto_value, 2)
    combined_invested = round(total_invested + crypto_invested, 2)
    combined_gain = round(combined_value - combined_invested, 2)
    combined_pct = round(((combined_value - combined_invested) / combined_invested) * 100, 2) if combined_invested > 0 else 0
    combined_color = "#00ff88" if combined_gain >= 0 else "#ff4444"
    combined_sign = "+" if combined_gain >= 0 else ""

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>My Financial Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta http-equiv="refresh" content="60">
        <style>
            * {box-sizing:border-box;margin:0;padding:0;}
            body {font-family:Arial,sans-serif;background:#1a1a2e;color:#fff;padding:15px;}
            h1 {color:#00d4ff;text-align:center;font-size:1.8em;margin-bottom:8px;}
            h2 {color:#00d4ff;font-size:1.2em;margin:20px 0 10px;}
            .crypto-title {color:#f7931a;}
            .timestamp {text-align:center;color:#888;margin-bottom:6px;font-size:0.85em;}
            .countdown {text-align:center;color:#00d4ff;margin-bottom:15px;font-size:0.85em;}
            .refresh-btn {display:block;width:100%;max-width:300px;margin:0 auto 20px;
            padding:12px;background:#00d4ff;color:#1a1a2e;border:none;border-radius:8px;
            font-size:1em;font-weight:bold;cursor:pointer;}
            .grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));
            gap:15px;margin-bottom:20px;}
            .card {background:#16213e;border-radius:10px;padding:18px;border:1px solid #0f3460;}
            .ticker {font-size:1.8em;font-weight:bold;color:#00d4ff;margin-bottom:5px;}
            .price {font-size:1.4em;margin-bottom:10px;}
            .row {display:flex;justify-content:space-between;border-bottom:1px solid #0f3460;
            padding:6px 0;font-size:0.95em;}
            .analyze-btn {width:100%;padding:12px;background:#00d4ff;color:#1a1a2e;border:none;
            border-radius:8px;font-weight:bold;cursor:pointer;margin:10px 0;font-size:1em;}
            .analyze-btn:hover {background:#00a8cc;}
            .summary-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));
            gap:15px;margin-bottom:20px;}
            .summary-card {background:#16213e;border-radius:10px;padding:20px;text-align:center;}
            .summary-title {font-size:1.1em;margin-bottom:12px;}
            .summary-value {font-size:1.6em;font-weight:bold;margin-top:8px;}
            .summary-row {display:flex;justify-content:space-between;padding:6px 0;
            border-bottom:1px solid #0f3460;font-size:0.9em;}
            @media (max-width:480px) {
                h1 {font-size:1.4em;}
                .ticker {font-size:1.5em;}
                .price {font-size:1.2em;}
                .card {padding:14px;}
            }
        </style>
        <script>
            var seconds = 60;
            function countdown() {
                document.getElementById('timer').innerText =
                'Auto refreshing in ' + seconds + ' seconds';
                if (seconds > 0) {seconds--; setTimeout(countdown, 1000);}
            }
            window.onload = countdown;

            function analyzeStock(ticker) {
                var analysisDiv = document.getElementById('analysis-' + ticker);
                var contentDiv = document.getElementById('analysis-content-' + ticker);
                analysisDiv.style.display = 'block';
                contentDiv.innerHTML = 'Generating analysis for ' + ticker + '...';
                fetch('/analyze/' + ticker)
                    .then(response => response.json())
                    .then(data => {
                        var html = '<div style="margin-bottom:10px;">';
                        html += '<div style="font-size:1em;font-weight:bold;color:#00d4ff;margin-bottom:8px;">' + data.company_name + '</div>';
                        html += '<div style="margin-bottom:4px;font-size:0.9em;">Price: $' + data.current_price + ' | ' + data.pe_text + '</div>';
                        html += '<div style="margin-bottom:4px;font-size:0.9em;">1M: ' + data.price_change_1m + '% | 3M: ' + data.price_change_3m + '%</div>';
                        html += '</div>';
                        html += '<div style="border-top:1px solid #00d4ff;padding-top:8px;margin-bottom:8px;">';
                        html += '<div style="color:' + data.rsi_color + ';margin-bottom:4px;font-size:0.9em;">' + data.rsi_text + '</div>';
                        html += '<div style="color:' + data.macd_color + ';margin-bottom:4px;font-size:0.9em;">' + data.macd_text + '</div>';
                        html += '<div style="color:' + data.bb_color + ';margin-bottom:8px;font-size:0.9em;">' + data.bb_text + '</div>';
                        html += '</div>';
                        html += '<div style="text-align:center;padding:8px;border-radius:5px;background:#1a1a2e;font-weight:bold;color:' + data.overall_color + ';margin-bottom:10px;">OVERALL: ' + data.overall + '</div>';
                        html += '<div style="border-top:1px solid #00d4ff;padding-top:10px;">';
                        html += '<div style="font-weight:bold;color:#00d4ff;margin-bottom:6px;">' + data.prediction.days_ahead + ' Day ML Prediction</div>';
                        html += '<div style="font-size:0.9em;margin-bottom:4px;">Current: $' + data.prediction.current_price + ' -> Predicted: $' + data.prediction.predicted_price + '</div>';
                        html += '<div style="color:' + data.prediction.color + ';font-weight:bold;font-size:0.95em;">' + data.prediction.outlook + ' (' + data.prediction.change_pct + '%)</div>';
                        html += '</div>';
                        contentDiv.innerHTML = html;
                    })
                    .catch(err => {
                        contentDiv.innerHTML = 'Error generating analysis. Please try again.';
                    });
            }
        </script>
    </head>
    <body>
        <h1>My Financial Dashboard</h1>
        <div class="timestamp">Last updated: """ + last_updated + """</div>
        <div class="countdown" id="timer">Auto refreshing in 60 seconds</div>
        <button class="refresh-btn" onclick="window.location.reload()">Refresh Now</button>

        <div class="summary-grid">
            <div class="summary-card" style="border:1px solid #00d4ff;">
                <div class="summary-title" style="color:#00d4ff;">Stock Portfolio</div>
                <div class="summary-row"><span>Invested</span><span>$""" + str(round(total_invested, 2)) + """</span></div>
                <div class="summary-row"><span>Value</span><span>$""" + str(round(total_value, 2)) + """</span></div>
                <div class="summary-value" style="color:""" + total_color + """;">""" + total_sign + """$""" + str(total_gain) + """ (""" + total_sign + str(total_pct) + """%)</div>
            </div>
            <div class="summary-card" style="border:1px solid #f7931a;">
                <div class="summary-title" style="color:#f7931a;">Crypto Portfolio</div>
                <div class="summary-row"><span>Invested</span><span>$""" + str(round(crypto_invested, 2)) + """</span></div>
                <div class="summary-row"><span>Value</span><span>$""" + str(round(crypto_value, 2)) + """</span></div>
                <div class="summary-value" style="color:""" + crypto_gain_color + """;">""" + crypto_gain_sign + """$""" + str(crypto_gain) + """ (""" + crypto_gain_sign + str(crypto_pct) + """%)</div>
            </div>
            <div class="summary-card" style="border:1px solid #00ff88;">
                <div class="summary-title" style="color:#00ff88;">Total Net Worth</div>
                <div class="summary-row"><span>Total Invested</span><span>$""" + str(combined_invested) + """</span></div>
                <div class="summary-row"><span>Total Value</span><span>$""" + str(combined_value) + """</span></div>
                <div class="summary-value" style="color:""" + combined_color + """;">""" + combined_sign + """$""" + str(combined_gain) + """ (""" + combined_sign + str(combined_pct) + """%)</div>
            </div>
        </div>

        <h2>Stocks</h2>
        <div class="grid">""" + stock_rows + """</div>

        <h2 class="crypto-title">Crypto</h2>
        <div class="grid">""" + crypto_rows + """</div>

    </body>
    </html>"""

    return html

@app.route("/analyze/<ticker>")
def analyze(ticker):
    data = generate_analysis(ticker)
    return jsonify(data)

if __name__ == "__main__":
    print("Dashboard starting...")
    print("Go to: http://127.0.0.1:5000")
    app.run(debug=True)