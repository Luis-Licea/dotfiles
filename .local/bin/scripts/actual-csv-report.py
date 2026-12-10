#!/usr/bin/env cached-nix-shell
#!nix-shell -p python3 python313Packages.xlsxwriter -i python3
from pathlib import Path
import csv
from datetime import datetime, date
from pprint import pprint
import xlsxwriter
from argparse import ArgumentParser

FONT_SIZE = 12
FONT_NAME = 'Open Sans Semibold'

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
    def in_range(date):
        return start <= parse_date(date) <= end
    data = [row for row in data if in_range(row['Date'])]
    return data

def validate_category_groups_and_categories(transactions):
    """
    Validate every transaction has a Category and Category_Group

    The report needs all transactions in the range to be categorized.
    """
    for transaction in transactions:
        if not transaction.get('Category') or not transaction.get('Category_Group'):
            raise ValueError(f'Transaction {transaction} has no Category')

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


def income_and_expenses(workbook, data, label, bold, bold_center, decimal, bold_decimal):
    worksheet = workbook.add_worksheet()
    worksheet.merge_range('A1:D1', f"Income and Expenses {label}", bold_center)

    row = 1
    headers = ['', 'Notes', 'Payer/Payee', 'Amount']
    for col, header in enumerate(headers):
        worksheet.write(row, col, header, bold_center)
    row += 1

    category_group_col = 0
    category_col = 1

    # Groups
    total = 0
    for category_group_name, category_group in data.items():
        worksheet.write(row, category_group_col, category_group_name, bold)
        row += 1

        # Categories
        for category_name, category in category_group.items():
            worksheet.write(row, category_col, category_name, bold)
            row += 1

            # Transactions
            subtotal = 0
            for transaction in category:
                for col, value in enumerate(['Date', 'Notes', 'Payee', 'Amount']):
                    if value == 'Amount':
                        subtotal += transaction[value]
                        total += transaction[value]
                    worksheet.write(row, col, transaction[value])
                row += 1

            worksheet.write(row, col - 1, 'Subtotal', bold)
            worksheet.write(row, col, subtotal, bold_decimal)
            row += 1

        row += 1 # Empty line for breaking Category_Group

    worksheet.write(row - 1, col - 1, 'Total', bold)
    worksheet.write(row - 1, col, total, bold_decimal)

    worksheet.set_column('A:A', 13) # Date
    worksheet.set_column('B:B', 25) # Payee
    worksheet.set_column('C:C', 30) # Notes
    worksheet.set_column('D:D', None, decimal) # Amount

def profit_summary(workbook, data, label, bold, bold_center, decimal):
    # Worksheet 2
    worksheet2 = workbook.add_worksheet()

    worksheet2.merge_range('A1:D1', f"Profit Summary {label}", bold_center)
    row = 1

    headers = ['Category', 'Income', 'Expense', 'Total']
    for col, header in enumerate(headers):
        worksheet2.write(row, col, header, bold_center)
    row += 1

    payment_total = 0
    deposit_total = 0
    # Groups
    for category_group_name, category_group in data.items():
        # Categories
        for category_name, category in category_group.items():
            col = 0 # Reset column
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


# Create a line chart for all the money earned. end_date can be None.
def line_chart(workbook, transactions, end_date):
    worksheet = workbook.add_worksheet()
    chart = workbook.add_chart({"type": "line"})
    date_format = workbook.add_format({"num_format": "yyyy/mm/dd"})

    # Widen the first column to display the dates.
    worksheet.set_column("A:A", 12)

    # Some data to be plotted in the worksheet.
    total = 0
    # row = 0
    dates = []
    amounts = []
    for transaction in reversed(transactions):
        transaction_date = parse_date(transaction['Date'])
        if end_date and transaction_date > end_date:
            continue
        total += transaction['Amount']
        dates.append(transaction_date)
        amounts.append(total)

    worksheet.write_column('A1', dates, date_format)
    worksheet.write_column('B1', amounts)

    # Write the date to the worksheet.

    # Add a series to the chart.
    chart.add_series(
        {
            "categories": f"=Sheet3!$A$1:$A${len(dates)}",
            "values": f"=Sheet3!$B$1:$B${len(amounts)}",
        }
    )

    num_font = {'name': FONT_NAME, 'size': FONT_SIZE}
    # Configure the X axis as a Date axis and set the max and min limits.
    chart.set_x_axis(
        {
            "date_axis": True,
            "min": dates[0],
            "max": dates[-1],
            "num_font": num_font

        }
    )

    chart.set_y_axis({ "num_font": num_font })

    # Turn off the legend.
    chart.set_legend({"none": True})

    # Insert the chart into the worksheet.
    worksheet.insert_chart("D2", chart)


def write_workbook(file_name: str, data, transactions, label: str, end_date):
    options = {'default_format_properties': {'font_size': FONT_SIZE, 'font_name': FONT_NAME}}

    # Create an new Excel file and add a worksheet.
    workbook = xlsxwriter.Workbook(file_name, options=options)


    # Add a bold format to use to highlight cells.
    bold = workbook.add_format({"bold": True})
    bold_center = workbook.add_format({ 'bold': True, 'align': 'center', 'valign': 'vcenter' })
    decimal = workbook.add_format({'num_format': '#,##0.00'})
    bold_decimal = workbook.add_format({'bold': True, 'num_format': '#,##0.00'})

    income_and_expenses(workbook, data, label, bold, bold_center, decimal, bold_decimal)
    profit_summary(workbook, data, label, bold, bold_center, decimal)
    line_chart(workbook, transactions, end_date)

    workbook.close()

if __name__ == '__main__':
    start_date_str = '2026-06-01'
    end_date_str = '2026-07-31'
    parser = ArgumentParser(description="Generate an income/expense report")
    parser.add_argument('-c', '--csv', metavar='CSV_FILE', type=Path, default='./Frost-Business-Checking.csv',
                        help='The path to the CSV file exported from actual-budget (default: %(default)s)')
    parser.add_argument('-r', '--range', nargs=2, metavar=('START_DATE', 'END_DATE'), type=datetime.fromisoformat, default=(parse_date(start_date_str), parse_date(end_date_str)),
                        help=f'The report date range in YYYY-MM-DD format (default: {start_date_str} {end_date_str})')
    parser.add_argument('-o', '--output', type=Path, default='Treasurer report',
                        help='The path to the output file (default: %(default)s)')

    args = parser.parse_args()

    start_date = args.range[0]
    end_date = args.range[1]
    #label = "from June 1 2026 to July 31 2026"
    label = f"from {start_date:%B %-d %Y} to {end_date:%B %-d %Y}"
    file_name = f"{args.output} {label}.xlsx"

    data = read_csv(args.csv)
    data = parse_amounts(data)

    # print(data[0])
    # print(len(data))
    data = remove_splits(data)
    data_range = get_transaction_in_time_range(data, start_date, end_date)
    # pprint(data_range)
    validate_category_groups_and_categories(data_range)

    # income, expense = get_income_and_expenses(data)
    # pprint(income)
    # pprint(expense)

    grouped_data = get_category_groups(data_range)
    grouped_data = group_categories(grouped_data)
    grouped_data = sort_category_groups(grouped_data)
    pprint(grouped_data)

    write_workbook(file_name, grouped_data, data, label, end_date)
