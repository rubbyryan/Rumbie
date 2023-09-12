import db
import pandas as pd
import xlsxwriter
import openpyxl


def data_to_excel_sheet(data, filename, sheetname):
    workbook = xlsxwriter.Workbook(filename)
     # Add a bold format to use to highlight cells.
    bold = workbook.add_format({'bold': True})
    worksheet = workbook.add_worksheet(sheetname)
    # Write the headers
    headers = list(data[0].keys())
    for col, header in enumerate(headers):
        worksheet.write(0, col, header, bold)
    for row,row_data in enumerate(data):
        for col, key in enumerate(row_data):
            worksheet.write(row+1, col, row_data[key])
    workbook.close()
    
def data_to_excel_sheet(data, filename, sheetname):
    # Load or create the excel file using openpyxl.load_workbook or openpyxl.Workbook method
    try:
        workbook = openpyxl.load_workbook(filename)
    except FileNotFoundError:
        workbook = openpyxl.Workbook()

    # Create or get the sheet using openpyxl.Workbook.create_sheet or openpyxl.Workbook.get_sheet_by_name method
    if sheetname in workbook.sheetnames:
        worksheet = workbook.get_sheet_by_name(sheetname)
    else:
        worksheet = workbook.create_sheet(sheetname)

    # Write the headers using openpyxl.Worksheet.cell method and bold font
    headers = list(data[0].keys())
    for col, header in enumerate(headers):
        worksheet.cell(row=1, column=col+1).value = header
        worksheet.cell(row=1, column=col+1).font = openpyxl.styles.Font(bold=True)
    
    # Write the data using openpyxl.Worksheet.cell method
    for row, row_data in enumerate(data):
        for col, key in enumerate(row_data):
            worksheet.cell(row=row+2, column=col+1).value = row_data[key]
    # Save the excel file using openpyxl.Workbook.save method
    workbook.save(filename)