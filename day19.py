import os
import subprocess
import sys

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def launch(file):
    try:
        subprocess.run([sys.executable, file])
    except KeyboardInterrupt:
        print("\nReturning to main menu...")

def show_menu():
    print("\n" + "=" * 55)
    print("   MY FINANCIAL OPERATING SYSTEM")
    print("   Built with Python | Powered by Live Data")
    print("=" * 55)

    print("\n  DASHBOARDS")
    print("  1 - Live Web Dashboard (stocks + crypto + analysis)")
    print("  2 - Portfolio Performance Charts")

    print("\n  PORTFOLIO MANAGEMENT")
    print("  3 - Stock Portfolio Tracker")
    print("  4 - Crypto Portfolio Tracker")

    print("\n  ANALYSIS & RESEARCH")
    print("  5 - Technical Analysis Engine (RSI, MACD, BB)")
    print("  6 - Stock Analysis Report Generator")
    print("  7 - Stock Screener")

    print("\n  TRADING TOOLS")
    print("  8 - Backtesting Engine")
    print("  9 - Alert System")

    print("\n  NEWS & RESEARCH")
    print("  10 - Financial News Aggregator")

    print("\n  11 - Exit")
    print("=" * 55)

def main():
    clear_screen()
    print("=" * 55)
    print("   WELCOME TO YOUR FINANCIAL OS")
    print("   30 Days. Built from scratch. All yours.")
    print("=" * 55)

    files = {
        "1": "day11.py",
        "2": "day24.py",
        "3": "day8.py",
        "4": "day26.py",
        "5": "day16.py",
        "6": "day21.py",
        "7": "day14.py",
        "8": "day28.py",
        "9": "day18.py",
        "10": "day29.py"
    }

    while True:
        show_menu()
        choice = input("\nEnter choice (1-11): ")

        if choice == "11":
            print("\nGoodbye. 30 days. One month. Keep building.")
            print("This is just the beginning. 🤝")
            break
        elif choice in files:
            launch(files[choice])
        else:
            print("Invalid choice. Try again.")

main()