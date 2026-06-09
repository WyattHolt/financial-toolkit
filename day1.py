balance = 1000
interest_rate = 0.05
years = 10

future_value = balance * (1 + interest_rate) ** years

print("Starting Balance: $", balance)
print("Interest Rate:", interest_rate * 100, "%")
print("Years:", years)
print("Future Value: $", round(future_value, 2))
def compound_interest(balance, interest_rate, years):
    future_value = balance * (1 + interest_rate) ** years
    gained = future_value - balance
    print("Starting Balance: $", balance)
    print("Interest Rate:", interest_rate * 100, "%")
    print("Years:", years)
    print("Future Value: $", round(future_value, 2))
    print("Total Gained: $", round(gained, 2))
    print("-------------------")

compound_interest(1000, 0.05, 10)
compound_interest(5000, 0.07, 20)
compound_interest(500, 0.10, 30)