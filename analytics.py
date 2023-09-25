import db
import pandas as pd
import openpyxl
import logging

header_dict = [
    {'departmentname': 'Department Name', 'format': 'General', 'totals': True},
    {'productcode': 'Product Code', 'format': 'General', 'totals': True},
    {'description': 'Description', 'format': 'General', 'totals': True},
    {'quantity': 'Quantity', 'format': 'General', 'totals': True},
    {'unitprice': 'Unit Price', 'format': 'General', 'totals': True},
    {'totalprice': 'Total Price', 'format': 'General', 'totals': True},
    {'currency': 'Currency', 'format': 'General', 'totals': True},
    {'productcode': 'Product Code',  'format': 'General', 'totals': True},
    {'description': ' Product Description',  'format': 'General', 'totals': True},
    {'category': 'Category',  'format': 'General', 'totals': True},
    {'supplier1': 'Supplier 1',  'format': 'General', 'totals': True},
    {'totalsales': 'Total Sales',  'format': 'General', 'totals': True},
    {'avecogs': 'Average Cost',  'format': 'General', 'totals': True},
    {'latestcogs': 'Latest Costs',  'format': 'General', 'totals': True},
    {'highestcogs': 'highest Costs',  'format': 'General', 'totals': True},
    {'gp': 'Gross Profit',  'format': '#,##0.00', 'totals': True},
    {'avgsellingprice': 'Average Selling Price',  'format': '#,##0.00', 'totals': True},
    {'minsellingprice': 'Minimum Selling Price',  'format': '#,##0.00', 'totals': True},
    {'maxsellingprice': 'Maximum Selling Price',  'format': '#,##0.00', 'totals': True},
    {'markup': 'Mark up',  'format': '#,##0.00', 'totals': True},
    {'margin': 'Margin',  'format': '#,##0.00', 'totals': True},
    {'unitssold': 'Units Sold',  'format': 'General', 'totals': True},
    {'individualsales': 'Individual Sales',  'format': '#,##0.00', 'totals': True},
    {'departmentname': 'Department Name', 'format': 'General', 'totals': True},
    {'turnover':'Turnover','format':'#,##0.00','totals':True}
    {'saleaccount':'Sale Account','format':'#,##0.00','totals':True}
    {'year':'Year','format':'#,##0.00','totals':True}
    {'month':'Month','format':'#,##0.00','totals':True}
    {'no_of_sales':'Number of sales','format':'#,##0.00','totals':True}
    {'currency':'Currency','format':'#,##0.00','totals':True}
    {'days':'Days','format':'#,##0.00','totals':True}
    {'reorderlevel':'Re-Order-Level','format':'#,##0.00','totals':True}
    {'unitsinstock':'Units in stock','format':'#,##0.00','totals':True}



]





def get_header_name(header):
    if header in header_dict.keys():
        return header_dict[header]
    else:
        return header.capitalize()
    
def get_column_format(header):
    if header in column_format.keys():
        return column_format[header]
    else:
        return 'General'


# Define a helper function to convert column number to letter
def colnum_string(n):
    string = ""
    while n > 0:
        n, remainder = divmod(n - 1, 26)
    string = chr(65 + remainder) + string
    return string
    
def data_to_excel_sheet(data, filename, sheetname):
    logging.info("Adding data to excel sheet - " + sheetname)
    # Load or create the excel file using openpyxl.load_workbook or openpyxl.Workbook method
    try:
        workbook = openpyxl.load_workbook(filename)
    except FileNotFoundError:
        workbook = openpyxl.Workbook()

    #Get the sheet using openpyxl.Workbook.create_sheet or openpyxl.Workbook.get_sheet_by_name method
    if sheetname in workbook.sheetnames:
        worksheet = workbook.get_sheet_by_name(sheetname)
        #Delete the sheet
        workbook.remove_sheet(worksheet)
    #Create a new sheet
    worksheet = workbook.create_sheet(sheetname)

    if len(data) == 0:
        logging.info("No data to add to excel sheet - " + sheetname)
    else:
        # Write the headers using openpyxl.Worksheet.cell method and bold font
        headers = list(data[0].keys())
        for col, header in enumerate(headers):
            worksheet.cell(row=1, column=col+1).value = get_header_name(header)
            worksheet.cell(row=1, column=col+1).font = openpyxl.styles.Font(bold=True)

        
        # Write the data using openpyxl.Worksheet.cell method
        for row, row_data in enumerate(data):
            for col, key in enumerate(row_data):
                worksheet.cell(row=row+2, column=col+1).value = row_data[key]
                worksheet.cell(row=row+2, column=col+1).number_format = get_column_format(key)
            # 
            #Add a column total at the bottom of the column
            for col, header in enumerate(headers):
                if isinstance(worksheet.cell(row=len(data)+1, column=col+1).value, int) or isinstance(worksheet.cell(row=len(data)+1, column=col+1).value, float):
                    worksheet.cell(row=len(data)+2, column=col+1).value = f"=SUM({colnum_string(col+1)}2:{colnum_string(col+1)}{len(data)+1})"
                    worksheet.cell(row=len(data)+2, column=col+1).font = openpyxl.styles.Font(bold=True)
                    worksheet.cell(row=len(data)+2, column=col+1).number_format = '#,##0.00'
                    worksheet.cell(row=len(data)+3, column=col+1).value = f"=AVERAGE({colnum_string(col+1)}2:{colnum_string(col+1)}{len(data)+1})"
                    worksheet.cell(row=len(data)+3, column=col+1).font = openpyxl.styles.Font(bold=True)
                    worksheet.cell(row=len(data)+3, column=col+1).number_format = '#,##0.00'


        # Format the table using openpyxl.worksheet.table.Table and TableStyleInfo objects
        # Define the table name and range
        table_name = "Table - " + sheetname 
        table_name = table_name.replace(" ", "_")
        table_range = f"A1:{colnum_string(len(headers))}{len(data)+1}"

        # Create a table object with the name and range
        table = openpyxl.worksheet.table.Table(displayName=table_name, ref=table_range)

        # Create a style object with a predefined style name and options
        style = openpyxl.worksheet.table.TableStyleInfo(name="TableStyleMedium9", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)

        # Assign the style to the table object
        table.tableStyleInfo = style

        # Add the table object to the worksheet using ws.add_table method
        worksheet.add_table(table)

        #Resize the columns using openpyxl.worksheet.worksheet.Worksheet.column_dimensions method
        for col in worksheet.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width

    # Save the excel file using openpyxl.Workbook.save method
    workbook.save(filename) 

