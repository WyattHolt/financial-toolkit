import json
import os
from datetime import datetime

DEALS_FILE = "deals.json"

def load_deals():
    if os.path.exists(DEALS_FILE):
        with open(DEALS_FILE, "r") as f:
            return json.load(f)
    return []

def save_deals(deals):
    with open(DEALS_FILE, "w") as f:
        json.dump(deals, f, indent=4)
    print("Deal saved successfully.")

def analyze_deal():
    print("\n" + "=" * 55)
    print("  REAL ESTATE DEAL ANALYZER")
    print("=" * 55)

    # Property Info
    address = input("\nProperty Address: ")
    property_type = input("Property Type (Single Family/Multi Family/Commercial): ")

    print("\n--- PURCHASE INFO ---")
    purchase_price = float(input("Purchase Price: $"))
    down_payment_pct = float(input("Down Payment %: ")) / 100
    interest_rate = float(input("Loan Interest Rate %: ")) / 100
    loan_term = int(input("Loan Term (years): "))
    closing_costs = float(input("Estimated Closing Costs: $"))
    rehab_costs = float(input("Rehab/Renovation Costs: $"))

    print("\n--- INCOME ---")
    monthly_rent = float(input("Expected Monthly Rent: $"))
    other_income = float(input("Other Monthly Income (laundry, parking etc): $"))
    vacancy_rate = float(input("Vacancy Rate % (typically 5-10): ")) / 100

    print("\n--- EXPENSES ---")
    property_tax = float(input("Annual Property Tax: $"))
    insurance = float(input("Annual Insurance: $"))
    property_mgmt_pct = float(input("Property Management % (0 if self managed): ")) / 100
    maintenance_pct = float(input("Annual Maintenance % of value (typically 1-2): ")) / 100
    utilities = float(input("Monthly Utilities paid by owner: $"))
    hoa = float(input("Monthly HOA fees (0 if none): $"))

    # ============================================
    # CALCULATIONS
    # ============================================

    # Loan calculations
    down_payment = purchase_price * down_payment_pct
    loan_amount = purchase_price - down_payment
    total_cash_needed = down_payment + closing_costs + rehab_costs

    # Monthly mortgage payment
    monthly_rate = interest_rate / 12
    num_payments = loan_term * 12
    if monthly_rate > 0:
        monthly_mortgage = loan_amount * (monthly_rate * (1 + monthly_rate) ** num_payments) / \
                          ((1 + monthly_rate) ** num_payments - 1)
    else:
        monthly_mortgage = loan_amount / num_payments

    # Income calculations
    gross_monthly_income = monthly_rent + other_income
    vacancy_loss = gross_monthly_income * vacancy_rate
    effective_monthly_income = gross_monthly_income - vacancy_loss
    annual_income = effective_monthly_income * 12

    # Expense calculations
    annual_property_mgmt = annual_income * property_mgmt_pct
    annual_maintenance = purchase_price * maintenance_pct
    annual_utilities = utilities * 12
    annual_hoa = hoa * 12

    total_annual_expenses = (property_tax + insurance + annual_property_mgmt +
                            annual_maintenance + annual_utilities + annual_hoa)

    monthly_expenses_no_mortgage = total_annual_expenses / 12

    # NOI
    noi = annual_income - total_annual_expenses

    # Cash flow
    annual_mortgage = monthly_mortgage * 12
    annual_cash_flow = noi - annual_mortgage
    monthly_cash_flow = annual_cash_flow / 12

    # Key metrics
    cap_rate = (noi / purchase_price) * 100
    cash_on_cash = (annual_cash_flow / total_cash_needed) * 100
    gross_rent_multiplier = purchase_price / (monthly_rent * 12)
    dscr = noi / annual_mortgage if annual_mortgage > 0 else 0

    # 1% rule check
    one_pct_rule = (monthly_rent / purchase_price) * 100
    one_pct_pass = "PASSES" if one_pct_rule >= 1 else "FAILS"

    # 5 year equity projection
    year5_balance = loan_amount
    for _ in range(60):
        interest_payment = year5_balance * monthly_rate
        principal_payment = monthly_mortgage - interest_payment
        year5_balance -= principal_payment
    equity_year5 = purchase_price - year5_balance

    # Deal rating
    if cash_on_cash >= 8 and cap_rate >= 6 and dscr >= 1.2:
        rating = "STRONG DEAL"
        rating_color = "BUY"
    elif cash_on_cash >= 5 and cap_rate >= 4 and dscr >= 1.0:
        rating = "DECENT DEAL"
        rating_color = "CONSIDER"
    else:
        rating = "WEAK DEAL"
        rating_color = "PASS"

    # ============================================
    # DISPLAY RESULTS
    # ============================================

    print("\n" + "=" * 55)
    print(f"  DEAL ANALYSIS - {address}")
    print(f"  {property_type}")
    print("=" * 55)

    print("\n--- PURCHASE SUMMARY ---")
    print(f"Purchase Price:        ${purchase_price:,.2f}")
    print(f"Down Payment:          ${down_payment:,.2f} ({down_payment_pct*100:.0f}%)")
    print(f"Loan Amount:           ${loan_amount:,.2f}")
    print(f"Closing Costs:         ${closing_costs:,.2f}")
    print(f"Rehab Costs:           ${rehab_costs:,.2f}")
    print(f"Total Cash Needed:     ${total_cash_needed:,.2f}")
    print(f"Monthly Mortgage:      ${monthly_mortgage:,.2f}")

    print("\n--- INCOME & EXPENSES ---")
    print(f"Gross Monthly Income:  ${gross_monthly_income:,.2f}")
    print(f"Vacancy Loss:          ${vacancy_loss:,.2f}")
    print(f"Effective Income:      ${effective_monthly_income:,.2f}")
    print(f"Monthly Expenses:      ${monthly_expenses_no_mortgage:,.2f}")
    print(f"Monthly Mortgage:      ${monthly_mortgage:,.2f}")
    print(f"Monthly Cash Flow:     ${monthly_cash_flow:,.2f}")
    print(f"Annual Cash Flow:      ${annual_cash_flow:,.2f}")

    print("\n--- KEY METRICS ---")
    print(f"NOI:                   ${noi:,.2f}")
    print(f"Cap Rate:              {cap_rate:.2f}%")
    print(f"Cash on Cash Return:   {cash_on_cash:.2f}%")
    print(f"DSCR:                  {dscr:.2f}")
    print(f"Gross Rent Multiplier: {gross_rent_multiplier:.2f}x")
    print(f"1% Rule:               {one_pct_rule:.2f}% - {one_pct_pass}")

    print("\n--- 5 YEAR PROJECTION ---")
    print(f"Equity After 5 Years:  ${equity_year5:,.2f}")
    print(f"Total Cash Flow 5yr:   ${annual_cash_flow * 5:,.2f}")
    print(f"Total Return 5yr:      ${(equity_year5 + annual_cash_flow * 5):,.2f}")

    print("\n" + "=" * 55)
    print(f"  DEAL VERDICT: {rating} - {rating_color}")
    print("=" * 55)

    # Explanations
    print("\n--- WHAT THIS MEANS ---")
    if monthly_cash_flow > 0:
        print(f"This property generates ${monthly_cash_flow:,.2f}/month after all expenses.")
    else:
        print(f"This property costs ${abs(monthly_cash_flow):,.2f}/month after all expenses.")

    if cap_rate >= 6:
        print(f"Cap rate of {cap_rate:.2f}% is strong for this market.")
    elif cap_rate >= 4:
        print(f"Cap rate of {cap_rate:.2f}% is acceptable but not exceptional.")
    else:
        print(f"Cap rate of {cap_rate:.2f}% is low - may not be worth the risk.")

    if dscr >= 1.25:
        print(f"DSCR of {dscr:.2f} is strong - lenders typically require 1.25+.")
    elif dscr >= 1.0:
        print(f"DSCR of {dscr:.2f} breaks even - tight for most lenders.")
    else:
        print(f"DSCR of {dscr:.2f} is below 1.0 - property does not cover debt.")

    # Save deal
    save_choice = input("\nSave this deal to your records? (y/n): ")
    if save_choice.lower() == "y":
        deals = load_deals()
        deal = {
            "date": datetime.now().strftime("%B %d, %Y"),
            "address": address,
            "type": property_type,
            "purchase_price": purchase_price,
            "monthly_rent": monthly_rent,
            "monthly_cash_flow": round(monthly_cash_flow, 2),
            "cap_rate": round(cap_rate, 2),
            "cash_on_cash": round(cash_on_cash, 2),
            "dscr": round(dscr, 2),
            "verdict": rating
        }
        deals.append(deal)
        save_deals(deals)

    return {
        "address": address,
        "monthly_cash_flow": monthly_cash_flow,
        "cap_rate": cap_rate,
        "cash_on_cash": cash_on_cash,
        "dscr": dscr,
        "verdict": rating
    }

def view_saved_deals():
    deals = load_deals()
    if not deals:
        print("\nNo deals saved yet.")
        return

    print("\n" + "=" * 55)
    print("  SAVED DEALS")
    print("=" * 55)

    for i, deal in enumerate(deals):
        print(f"\n{i+1}. {deal['address']}")
        print(f"   Type:          {deal['type']}")
        print(f"   Purchase:      ${deal['purchase_price']:,.2f}")
        print(f"   Monthly Rent:  ${deal['monthly_rent']:,.2f}")
        print(f"   Cash Flow:     ${deal['monthly_cash_flow']:,.2f}/mo")
        print(f"   Cap Rate:      {deal['cap_rate']}%")
        print(f"   CoC Return:    {deal['cash_on_cash']}%")
        print(f"   DSCR:          {deal['dscr']}")
        print(f"   Verdict:       {deal['verdict']}")
        print(f"   Date:          {deal['date']}")
        print("-" * 40)

def compare_deals():
    deals = load_deals()
    if len(deals) < 2:
        print("\nNeed at least 2 saved deals to compare.")
        return

    print("\n" + "=" * 55)
    print("  DEAL COMPARISON")
    print("=" * 55)
    print(f"\n{'Address':<25} {'Cap Rate':>10} {'CoC':>8} {'DSCR':>8} {'CF/mo':>10} {'Verdict':>12}")
    print("-" * 75)

    for deal in deals:
        print(f"{deal['address'][:24]:<25} {deal['cap_rate']:>9}% {deal['cash_on_cash']:>7}% "
              f"{deal['dscr']:>8} ${deal['monthly_cash_flow']:>9,.2f} {deal['verdict']:>12}")

def main():
    while True:
        print("\nREAL ESTATE DEAL ANALYZER")
        print("=" * 55)
        print("1 - Analyze a new deal")
        print("2 - View saved deals")
        print("3 - Compare all deals")
        print("4 - Exit")

        choice = input("\nEnter choice (1-4): ")

        if choice == "1":
            analyze_deal()
        elif choice == "2":
            view_saved_deals()
        elif choice == "3":
            compare_deals()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

main()