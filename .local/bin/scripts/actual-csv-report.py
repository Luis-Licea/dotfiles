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
    def in_range(date):
        return start <= parse_date(date) <= end
    data = [row for row in data if in_range(row['Date'])]
    return data

# The report needs all transactions in the range to be categorized.
def validate_category_groups_and_categories(transactions):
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


def income_and_expenses(workbook, data, label, bold, bold_center, decimal):
    worksheet = workbook.add_worksheet()
    worksheet.merge_range('A1:D1', f"Income and Expenses {label}", bold_center)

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

def profit_summary(workbook, data, label, bold, bold_center, decimal):
    # Worksheet 2
    worksheet2 = workbook.add_worksheet()

    worksheet2.merge_range('A1:D1', f"Profit Summary {label}", bold_center)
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
        date = parse_date(transaction['Date'])
        if end_date and date > end_date:
            continue
        total += transaction['Amount']
        dates.append(date)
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

    # Configure the X axis as a Date axis and set the max and min limits.
    chart.set_x_axis(
        {
            "date_axis": True,
            "min": dates[0],
            "max": dates[-1],
        }
    )

    # Turn off the legend.
    chart.set_legend({"none": True})

    # Insert the chart into the worksheet.
    worksheet.insert_chart("D2", chart)


def write_workbook(data, transactions, label, end_date):
    # font_name = 'Calibri'
    font_name = 'Open Sans Semibold'
    font_size = 12

    # Create an new Excel file and add a worksheet.
    workbook = xlsxwriter.Workbook("TreasurerReport.xlsx")

    # Set global font and font size
    workbook.formats[0].set_font_name(font_name)
    workbook.formats[0].set_font_size(font_size)

    # Add a bold format to use to highlight cells.
    bold = workbook.add_format({"bold": True})
    bold_center = workbook.add_format({ 'bold': True, 'align': 'center', 'valign': 'vcenter' })
    decimal = workbook.add_format({'num_format': '#,##0.00'})

    income_and_expenses(workbook, data, label, bold, bold_center, decimal)
    profit_summary(workbook, data, label, bold, bold_center, decimal)
    line_chart(workbook, transactions, end_date)

    workbook.close()

if __name__ == '__main__':
    current_dir = Path(__file__).parent.resolve()
    csv_path = current_dir / './Frost-Business-Checking.csv'

    start_date = parse_date("2026-06-01")
    end_date = parse_date("2026-07-31")
    label = "for June and July 2026"

    #start_date = parse_date("2026-04-01")
    #end_date = parse_date("2026-05-31")
    #label = "for April and May 2026"

    data = read_csv(csv_path)
    data = parse_amounts(data)

    # print(data[0])
    # print(len(data))
    data = remove_splits(data)
    data_range = get_transaction_in_time_range(data, start_date, end_date)
    # pprint(data_range)
    validate_category_groups_and_categories(data_range)

    # TODO: validate every transaction has a Category and Category_Group
    # income, expense = get_income_and_expenses(data)
    # pprint(income)
    # pprint(expense)

    grouped_data = get_category_groups(data_range)
    grouped_data = group_categories(grouped_data)
    grouped_data = sort_category_groups(grouped_data)
    pprint(grouped_data)

    write_workbook(grouped_data, data, label, end_date)
