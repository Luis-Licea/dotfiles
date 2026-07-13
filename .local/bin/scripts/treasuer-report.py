#!/usr/bin/env python3
from pathlib import Path
import csv
from datetime import datetime
from pprint import pprint
import xlsxwriter


def read_csv(csv_path):
    # Reading as a dictionary
    with open(csv_path, newline='', mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        data = [row for row in reader]
    return data

def parse_amounts(data):
    for row in data:
        row['Amount'] = float(row['Amount'])
    return data

# Remove entries that have been split, otherwise they will be double-counted.
def remove_splits(data):
    data = [row for row in data if not row['Notes'].startswith('(SPLIT INTO ')]
    return data

# Parse a string into a date object.
def parse_date(date_string):
    return datetime.strptime(date_string, "%Y-%m-%d")

# Return transactions within the given time range.
def get_transaction_in_time_range(data, start, end):
    in_range = lambda date: start <= parse_date(date) <= end
    data = [row for row in data if in_range(row['Date'])]
    return data

# Return the income and expense transactions.
def get_income_and_expenses(data):
    income = []
    expense = []
    for row in data:
        if row['Amount'] >= 0:
            income.append(row)
        else:
            expense.append(row)

    return (income, expense)

def get_category_groups(data):
    category_groups = {}
    for row in data:
        category_group = row['Category_Group']
        category_groups.setdefault(category_group, [])
        category_groups[category_group].append(row)
    return category_groups

def get_categories(data):
    categories = {}
    for row in data:
        category = row['Category']
        categories.setdefault(category, [])
        categories[category].append(row)
    return categories

# Group transactions by Category_Group and Category.
def group_categories(data):
    return {key: get_categories(value) for key, value in data.items()}

def sort_category_groups(data):
    sorted_data = {}

    for key in ['Membership Dues', 'Income', 'Events', 'Expenses']:
        if data.get(key):
            sorted_data[key] = data[key]

    if len(data.keys()) != len(sorted_data.keys()):
        raise Exception('Missing category groups to sort.')

    return sorted_data

def write_workbook(data):
    font_name = 'Calibry'
    font_size = 12
    months = "June and July 2026"

    # Create an new Excel file and add a worksheet.
    workbook = xlsxwriter.Workbook("TreasurerReport.xlsx")
    worksheet = workbook.add_worksheet()

    # Set global font and font size
    workbook.formats[0].set_font_name(font_name)
    workbook.formats[0].set_font_size(font_size)

    # Add a bold format to use to highlight cells.
    bold = workbook.add_format({"bold": True})
    bold_center = workbook.add_format({ 'bold': True, 'align': 'center', 'valign': 'vcenter' })
    center = workbook.add_format({ 'align': 'center', 'valign': 'vcenter' })
    decimal = workbook.add_format({'num_format': '#,##0.00'})

    # Insert an image.
    # worksheet.insert_image("B5", "logo.png")

    worksheet.merge_range('A1:D1', f"Income and Expenses for {months}", bold_center)

    row = 1
    headers = ['', 'Notes', 'Payee', 'Amount']
    for col, header in enumerate(headers):
        worksheet.write(row, col, header, bold_center)
    row += 1

    category_group_col = 0
    category_col = 1

    # Groups
    for category_group_name, category_group in data.items():
        worksheet.write(row, category_group_col, category_group_name, bold)
        print(row, col, category_group_name)
        row += 1

        # Categories
        for category_name, category in category_group.items():
            worksheet.write(row, category_col, category_name, bold)
            row += 1

            # Transactions
            for transaction in category:
                for col, value in enumerate(['Date', 'Notes', 'Payee', 'Amount']):
                    worksheet.write(row, col, transaction[value])
                row += 1

        row += 1 # Empty line for breaking Category_Group

    worksheet.set_column('A:A', 13) # Date
    worksheet.set_column('B:B', 25) # Payee
    worksheet.set_column('C:C', 30) # Notes
    worksheet.set_column('D:D', None, decimal) # Amount

    # Worksheet 2
    worksheet2 = workbook.add_worksheet()

    worksheet2.merge_range('A1:D1', f"Profit Summary for {months}", bold_center)
    row = 1

    headers = ['Category', 'Payment', 'Deposit', 'Total']
    for col, header in enumerate(headers):
        worksheet2.write(row, col, header, bold_center)
    row += 1

    payment_total = 0
    deposit_total = 0
    # Groups
    for category_group_name, category_group in data.items():
        # Categories
        for category_name, category in category_group.items():
            col = 0
            worksheet2.write(row, col, category_name, bold)
            col += 1

            # Transactions
            payment = 0
            deposit = 0
            for transaction in category:
                value = transaction['Amount']
                if value >= 0:
                    payment += value
                    payment_total += value
                else:
                    deposit += value
                    deposit_total += value

            worksheet2.write(row, col, payment, decimal)
            col += 1
            worksheet2.write(row, col, deposit, decimal)
            col += 1
            worksheet2.write(row, col, payment + deposit, decimal)
            row += 1 # Next category

    col = 0 # Reset columns
    worksheet2.write(row, col, "Total", bold)
    col += 1
    worksheet2.write(row, col, payment_total, decimal)
    col += 1
    worksheet2.write(row, col, deposit_total, decimal)
    col += 1
    worksheet2.write(row, col, payment_total + deposit_total, decimal)
    col = 0 # Reset columns
    row += 1

    worksheet2.set_column('A:A', 20) # Category

    workbook.close()

if __name__ == '__main__':
    start_date = parse_date("2026-06-01")
    end_date = parse_date("2026-07-31")

    current_dir = Path(__file__).parent.resolve()
    csv_path = current_dir / './Frost-Business-Checking.csv'


    data = read_csv(csv_path)
    data = parse_amounts(data)
    # print(data[0])
    # print(len(data))
    data = remove_splits(data)
    data = get_transaction_in_time_range(data, start_date, end_date)
    pprint(data)

    # TODO: validate every transaction has a Category and Category_Group
    # income, expense = get_income_and_expenses(data)
    # pprint(income)
    # pprint(expense)

    data = get_category_groups(data)
    # pprint(data)

    data = group_categories(data)
    data = sort_category_groups(data)

    write_workbook(data)
