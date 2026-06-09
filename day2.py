# Personal Portfolio Tracker - Day 2 Project
print("=" * 40)
print("   PERSONAL INVESTMENT TRACKER")
print("=" * 40)

# Portfolio data
stocks = ["AAPL", "GOOGL", "TSLA", "MSFT", "BTC"]
prices = [189.50, 175.23, 245.67, 415.32, 67890.12]

# Display current portfolio
print("\nCurrent Portfolio:")
for i in range(len(stocks)):
    print(stocks[i], "->", "$" + str(prices[i]))

# Personal investment calculator
print("\nInvestment Calculator:")
name = input("Enter stock name: ")
amount = float(input("Enter amount invested: $"))
growth = float(input("Enter expected annual growth %: "))
years = int(input("Enter number of years: "))

future = amount * (1 + growth/100) ** years
profit = future - amount

print("\n--- Your Results ---")
print("Stock:", name)
print("Amount Invested: $", amount)
print("Future Value: $", round(future, 2))
print("Total Profit: $", round(profit, 2))
print("\n" + "=" * 40)
