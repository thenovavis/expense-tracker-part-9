#!/usr/bin/env python3
"""
Personal Expense Tracker
Track expenses with categories and monthly summaries.
Includes budget warnings and CSV storage.
"""

import csv
import os
from datetime import datetime
from typing import List, Dict
from collections import defaultdict

EXPENSE_FILE = "expenses.csv"

def load_expenses() -> List[Dict]:
    """Load expenses from CSV file."""
    if not os.path.exists(EXPENSE_FILE):
        return []
    
    expenses = []
    try:
        with open(EXPENSE_FILE, 'r', newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row['amount'] = float(row['amount'])
                expenses.append(row)
    except (IOError, ValueError):
        pass
    
    return expenses

def save_expense(category: str, amount: float, date: str, description: str = "") -> None:
    """Save a new expense to CSV file."""
    file_exists = os.path.exists(EXPENSE_FILE)
    
    with open(EXPENSE_FILE, 'a', newline='') as f:
        fieldnames = ['date', 'category', 'amount', 'description', 'timestamp']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()
        
        writer.writerow({
            'date': date,
            'category': category,
            'amount': amount,
            'description': description,
            'timestamp': datetime.now().isoformat()
        })
    
    print(f"Added expense: ${amount:.2f} for {category} on {date}")

def add_expense() -> None:
    """Add a new expense interactively."""
    print("\nAdd New Expense")
    print("-" * 20)
    
    try:
        amount = float(input("Amount ($): "))
        if amount <= 0:
            print("Amount must be positive!")
            return
        
        print("\nCategories:")
        categories = ["Food", "Transport", "Entertainment", "Shopping", "Bills", "Health", "Other"]
        for i, cat in enumerate(categories, 1):
            print(f"{i}. {cat}")
        
        try:
            cat_choice = int(input("Select category (1-7): "))
            if 1 <= cat_choice <= 7:
                category = categories[cat_choice - 1]
            else:
                category = input("Custom category: ").strip() or "Other"
        except ValueError:
            category = input("Custom category: ").strip() or "Other"
        
        date = input("Date (YYYY-MM-DD) [press Enter for today]: ").strip()
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        else:
            # Validate date format
            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                print("Invalid date format! Using today's date.")
                date = datetime.now().strftime("%Y-%m-%d")
        
        description = input("Description (optional): ").strip()
        
        save_expense(category, amount, date, description)
        
    except ValueError:
        print("Invalid amount! Please enter a valid number.")

def get_monthly_summary(year: int, month: int, budget: float = None) -> Dict:
    """Get monthly expense summary."""
    expenses = load_expenses()
    month_expenses = []
    
    for expense in expenses:
        expense_date = datetime.strptime(expense['date'], "%Y-%m-%d")
        if expense_date.year == year and expense_date.month == month:
            month_expenses.append(expense)
    
    # Calculate totals by category
    category_totals = defaultdict(float)
    total = 0.0
    
    for expense in month_expenses:
        category_totals[expense['category']] += expense['amount']
        total += expense['amount']
    
    return {
        'expenses': month_expenses,
        'category_totals': dict(category_totals),
        'total': total,
        'budget': budget,
        'over_budget': budget and total > budget
    }

def show_monthly_summary() -> None:
    """Display monthly expense summary."""
    print("\nMonthly Expense Summary")
    print("-" * 25)
    
    # Get current month/year or custom
    use_current = input("Use current month? (Y/n): ").strip().lower()
    
    if use_current != 'n':
        now = datetime.now()
        year, month = now.year, now.month
    else:
        try:
            year = int(input("Year (YYYY): "))
            month = int(input("Month (1-12): "))
            if not (1 <= month <= 12):
                raise ValueError
        except ValueError:
            print("Invalid input! Using current month.")
            now = datetime.now()
            year, month = now.year, now.month
    
    # Get budget
    budget_input = input("Monthly budget (optional): $").strip()
    budget = float(budget_input) if budget_input else None
    
    summary = get_monthly_summary(year, month, budget)
    
    if not summary['expenses']:
        print(f"No expenses found for {datetime(year, month, 1).strftime('%B %Y')}")
        return
    
    month_name = datetime(year, month, 1).strftime('%B %Y')
    print(f"\n{month_name} Summary")
    print("=" * 40)
    
    # Show expenses by category
    print("\nBy Category:")
    for category, amount in sorted(summary['category_totals'].items(), key=lambda x: x[1], reverse=True):
        percentage = (amount / summary['total']) * 100
        print(f"  {category}: ${amount:.2f} ({percentage:.1f}%)")
    
    # Show total and budget info
    print(f"\nTotal Expenses: ${summary['total']:.2f}")
    
    if summary['budget']:
        print(f"Budget: ${summary['budget']:.2f}")
        remaining = summary['budget'] - summary['total']
        print(f"Remaining: ${remaining:.2f}")
        
        if summary['over_budget']:
            print(f"*** OVER BUDGET BY ${abs(remaining):.2f} ***")
        else:
            print(f"Under budget by ${remaining:.2f}")
    
    # Show recent expenses
    print(f"\nRecent Expenses (last 10):")
    recent_expenses = sorted(summary['expenses'], key=lambda x: x['timestamp'], reverse=True)[:10]
    for expense in recent_expenses:
        desc = f" - {expense['description']}" if expense['description'] else ""
        print(f"  {expense['date']}: ${expense['amount']:.2f} ({expense['category']}){desc}")

def list_all_expenses() -> None:
    """List all expenses."""
    expenses = load_expenses()
    
    if not expenses:
        print("No expenses found.")
        return
    
    print("\nAll Expenses")
    print("-" * 40)
    
    for expense in sorted(expenses, key=lambda x: x['date'], reverse=True):
        desc = f" - {expense['description']}" if expense['description'] else ""
        print(f"{expense['date']}: ${expense['amount']:.2f} ({expense['category']}){desc}")

def set_budget_warning() -> None:
    """Set and check budget warnings."""
    expenses = load_expenses()
    
    if not expenses:
        print("No expenses found. Add some expenses first!")
        return
    
    try:
        budget = float(input("Enter monthly budget: $"))
        if budget <= 0:
            print("Budget must be positive!")
            return
        
        now = datetime.now()
        summary = get_monthly_summary(now.year, now.month, budget)
        
        print(f"\nBudget Analysis for {now.strftime('%B %Y')}")
        print(f"Budget: ${budget:.2f}")
        print(f"Spent: ${summary['total']:.2f}")
        
        remaining = budget - summary['total']
        percentage_used = (summary['total'] / budget) * 100
        
        print(f"Remaining: ${remaining:.2f}")
        print(f"Budget used: {percentage_used:.1f}%")
        
        if percentage_used >= 100:
            print("!!! BUDGET EXCEEDED !!!")
        elif percentage_used >= 80:
            print("Warning: Budget nearly exceeded!")
        elif percentage_used >= 60:
            print("Notice: More than 60% of budget used.")
        else:
            print("Budget status: Good")
            
    except ValueError:
        print("Invalid budget amount!")

def main():
    """Main menu."""
    while True:
        print("\n" + "=" * 40)
        print("PERSONAL EXPENSE TRACKER")
        print("=" * 40)
        print("1. Add Expense")
        print("2. Monthly Summary")
        print("3. List All Expenses")
        print("4. Budget Warning Check")
        print("5. Exit")
        
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == '1':
            add_expense()
        elif choice == '2':
            show_monthly_summary()
        elif choice == '3':
            list_all_expenses()
        elif choice == '4':
            set_budget_warning()
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
