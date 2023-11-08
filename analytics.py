import db
import pandas as pd
import openpyxl
import logging
from openpyxl.styles.borders import Border, Side
import random, string

light_blue = '55a6f2'
table_color_1 = 'b7cce5'
table_color_2 = 'dce6f2'
total_border = Border(
top=Side(style='thin'),
bottom=Side(style='double'))
thin_border = Border(top=Side(style='thin', color=light_blue),
                     left=Side(style='thin', color=light_blue),
                     right=Side(style='thin', color=light_blue),
                     bottom=Side(style='thin', color=light_blue))
white_thin_border = Border(top=Side(style='thin', color='FFFFFF'),
                     left=Side(style='thin', color='FFFFFF'),
                     right=Side(style='thin', color='FFFFFF'),
                     bottom=Side(style='thin', color='FFFFFF'))

title_border = Border(bottom=Side(style='thick', color='2287C2'))

header_dicts = [
    {'departmentname': 'Department Name', 'format': 'General', 'totals': False},
    {'productcode': 'Product Code', 'format': 'General', 'totals': False},
    {'description': 'Description', 'format': 'General', 'totals': False},
    {'quantity': 'Quantity', 'format': '#,##0', 'totals': True},
    {'unitprice': 'Unit Price', 'format': '#,##0.00', 'totals': True},
    {'totalprice': 'Total Price', 'format': '#,##0.00', 'totals': True},
    {'currency': 'Currency', 'format': '#,##0.00', 'totals': True},
    {'description': ' Product Description',  'format': 'General', 'totals': False},
    {'category': 'Category',  'format': 'General', 'totals': False},
    {'supplier1': 'Supplier 1',  'format': 'General', 'totals': False},
    {'totalsales': 'Total Sales',  'format':'#,##0.00', 'totals': True},
    {'avecogs': 'Average Cost', 'format': '#,##0.00', 'totals': True},
    {'latestcogs': 'Latest Costs',  'format':'#,##0.00', 'totals': True},
    {'highestcogs': 'highest Costs', 'format': '#,##0.00', 'totals': True},
    {'gp': 'Gross Profit',  'format': '#,##0.00', 'totals': True},
    {'profit': 'Profit',  'format': '#,##0.00', 'totals': True},
    {'avgsellingprice': 'Average Selling Price',  'format': '#,##0.00', 'totals': True},
    {'minsellingprice': 'Minimum Selling Price',  'format': '#,##0.00', 'totals': True},
    {'maxsellingprice': 'Maximum Selling Price',  'format': '#,##0.00', 'totals': True},
    {'markup': 'Mark up',  'format': '#,##0.00', 'totals': True},
    {'margin': 'Margin',  'format': '#,##0.00', 'totals': True},
    {'unitssold': 'Units Sold',  'format': '#,##0', 'totals': True},
    {'individualsales': 'Individual Sales', 'format': '#,##0', 'totals': True},
    {'departmentname': 'Department Name', 'format': 'General', 'totals': False},
    {'turnover':'Turnover','format':'#,##0.00','totals':True},
    {'saleaccount':'Sale Account','format':'#,##0.00','totals':True},
    {'year':'Year','format':'0','totals':False},
    {'month':'Month','format':'General','totals':False},
    {'no_of_sales':'Number of sales','format':'#,##0','totals':True},
    {'days':'Days','format':'#,##0','totals':False},
    {'reorderlevel':'Re-Order-Level','format':'#,##0','totals':False},
    {'unitsinstock':'Units in stock','format':'#,##0','totals':False},
    {'saledate':'Saledate','format':'DD-MM-YYYY','totals':False},
    {'fullname':'Full Name','format':'General','totals':False},
    {'sessionid':'Session/Shift No.','format':'General','totals':False},
    {'starttime':'Start Time','format':'DD-MM-YYYY HH:MM:SS','totals':False},
    {'endtime':'End Time','format':'DD-MM-YYYY HH:MM:SS','totals':False},
    {'method': 'Payment Method', 'format': 'General', 'totals': False},
    {'abbrev': 'Currency', 'format': 'General', 'totals': False},
    {'sysamount': 'System Amount', 'format': '#,##0.00', 'totals': True},
    {'cashieramount': 'Cashier Amount', 'format': '#,##0.00', 'totals': True},
    {'varamount': 'Variance', 'format': '#,##0.00', 'totals': True},
    {'date':'Date','format':'DD-MM-YYYY','totals':False},
]


def get_header_name(header):
    h = ''
    for header_dict in header_dicts:
        if header in header_dict.keys():
            h = header_dict[header]
            break
    if h == '':
        h = header
    return h.capitalize()

def get_column_format(header):
    f = 'General'  
    for header_dict in header_dicts:
        if header in header_dict.keys():
            f = header_dict['format']
            break
    return f

def get_column_totals(header):
    t = False 
    for header_dict in header_dicts:
        if header in header_dict.keys():
            t = header_dict['totals']
            break
    return t
    
# Define a helper function to convert column number to letter
def colnum_string(n):
    string = ""
    while n > 0:
        n, remainder = divmod(n - 1, 26)
    string = chr(65 + remainder) + string
    return string
    
def data_to_excel_sheet(data, filename, sheetname,  start_row=3, start_col=1):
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
        # Write and format table title
        worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(data[0].keys()))
        worksheet.cell(row=1, column=1).value = sheetname
        worksheet.cell(row=1, column=1).font = openpyxl.styles.Font(bold=True, size=16)
        worksheet.cell(row=1, column=1).alignment = openpyxl.styles.Alignment(horizontal='center')
        worksheet.cell(row=1, column=1).border = title_border

        worksheet.cell(row=2, column=1).value = '=HYPERLINK("#DASHBOARD!A1","Go to Dashboard")'
        worksheet.cell(row=2, column=1).font = openpyxl.styles.Font(bold=True, size=12, color='2287C2', underline='single')
        # img = openpyxl.drawing.image.Image('back_button1.jpeg')
        # img.anchor = 'A1'
        # worksheet.add_image(img)

        # Write the headers using openpyxl.Worksheet.cell method and bold font
        headers = list(data[0].keys())
        for col, header in enumerate(headers):
            worksheet.cell(row=start_row, column=col+start_col).value = get_header_name(header).upper()
            worksheet.cell(row=start_row, column=col+start_col).font = openpyxl.styles.Font(bold=True)

        
        # Write the data using openpyxl.Worksheet.cell method
        for row, row_data in enumerate(data):
            for col, key in enumerate(row_data):
                worksheet.cell(row=row+start_row+1, column=col+start_col).value = row_data[key]
                worksheet.cell(row=row+start_row+1, column=col+start_col).number_format = get_column_format(key)
            # 
            #Add a column total at the bottom of the column
            # for col, header in enumerate(headers):
            #     if col < 1:
            #         worksheet.cell(row=len(data)+2, column=col+1).value = "Total"
            #         worksheet.cell(row=len(data)+2, column=col+1).font = openpyxl.styles.Font(bold=True)
            #         worksheet.cell(row=len(data)+3, column=col+1).value = "Average"
            #         worksheet.cell(row=len(data)+3, column=col+1).font = openpyxl.styles.Font(bold=True)
            #     if get_column_totals(header):
            #         worksheet.cell(row=len(data)+2, column=col+1).value = f"=SUM({colnum_string(col+1)}2:{colnum_string(col+1)}{len(data)+1})"
            #         worksheet.cell(row=len(data)+2, column=col+1).font = openpyxl.styles.Font(bold=True)
            #         worksheet.cell(row=len(data)+2, column=col+1).number_format = '#,##0.00'
            #         worksheet.cell(row=len(data)+2, column=col+1).border = total_border
            #         worksheet.cell(row=len(data)+3, column=col+1).value = f"=AVERAGE({colnum_string(col+1)}2:{colnum_string(col+1)}{len(data)+1})"
            #         worksheet.cell(row=len(data)+3, column=col+1).font = openpyxl.styles.Font(bold=True)
            #         worksheet.cell(row=len(data)+3, column=col+1).number_format = '#,##0.00'
            #         worksheet.cell(row=len(data)+3, column=col+1).border = total_border


        # Format the table using openpyxl.worksheet.table.Table and TableStyleInfo objects
        # Define the table name and range
        table_name = "Table - " + sheetname 
        table_name = table_name.replace(" ", "_")
        start_column_letter = colnum_string(start_col)
        table_range = f"{start_column_letter}{start_row}:{colnum_string(len(headers)+start_col-1)}{len(data)+3+start_row}"

        # Create a table object with the name and range
        table = openpyxl.worksheet.table.Table(displayName=table_name, ref=table_range)

        # Create a style object with a predefined style name and options
        style = openpyxl.worksheet.table.TableStyleInfo(name="TableStyleMedium9", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)

        # Assign the style to the table object
        table.tableStyleInfo = style

        # Add the table object to the worksheet using ws.add_table method
        worksheet.add_table(table)

        #Resize the columns using openpyxl.worksheet.worksheet.Worksheet.column_dimensions method
        for c, col in enumerate(worksheet.columns):
            max_length = 0
            column = col[start_col].column_letter
            for cell in col:
                cell.number_format =  get_column_format(headers[c])
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            worksheet.column_dimensions[column].width = adjusted_width

    # Save the excel file using openpyxl.Workbook.save method
    workbook.save(filename) 


def session_summary_data_to_excel_sheet(data, filename, sheetname,  start_row=3, start_col=1):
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
        # Write and format table title
        worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(data[0].keys()))
        worksheet.cell(row=1, column=1).value = sheetname
        worksheet.cell(row=1, column=1).font = openpyxl.styles.Font(bold=True, size=16)
        worksheet.cell(row=1, column=1).alignment = openpyxl.styles.Alignment(horizontal='center')
        worksheet.cell(row=1, column=1).border = title_border

        worksheet.cell(row=2, column=1).value = '=HYPERLINK("#DASHBOARD!A1","Go to Dashboard")'
        worksheet.cell(row=2, column=1).font = openpyxl.styles.Font(bold=True, size=12, color='2287C2', underline='single')
        # Merge the 3 columns
        worksheet.merge_cells(start_row=2, start_column=start_col, end_row=2, end_column=3)
        # Write the headers using openpyxl.Worksheet.cell method and bold font
        headers = list(data[0].keys())
        for col, header in enumerate(headers):
            worksheet.cell(row=start_row+1, column=col+start_col).value = get_header_name(header)
            worksheet.cell(row=start_row+1, column=col+start_col).font = openpyxl.styles.Font(bold=True, size=12, color='FFFFFF')

        #Add blue background to headers
        for c in range(1,len(headers)+1):
            worksheet.cell(row=start_row+1, column=c).fill = openpyxl.styles.PatternFill(start_color='3221cc', end_color='3221cc', fill_type='solid')

        #Set Column Widths
        worksheet.column_dimensions['A'].width = 2.5
        worksheet.column_dimensions['B'].width = 2.5
        worksheet.column_dimensions['C'].width = 12
        worksheet.column_dimensions['D'].width = 18
        worksheet.column_dimensions['E'].width = 18
        worksheet.column_dimensions['F'].width = 20
        worksheet.column_dimensions['G'].width = 8.7
        worksheet.column_dimensions['H'].width = 15.5
        worksheet.column_dimensions['I'].width = 15.5
        worksheet.column_dimensions['J'].width = 15.5

        # Merge the first 3 columns
        worksheet.merge_cells(start_row=start_row+1, start_column=start_col, end_row=start_row+1, end_column=3)
        prev_date = ''
        fullname = ''
        currency = ''
        sysamnt = {}
        cashieramnt = {}
        varamnt = {}
        last_row = start_row
        for row, row_data in enumerate(data):
            if row == 0:
                last_row = last_row +2
            else:
                last_row = last_row +1
            group_changed = False
            if prev_date != row_data['date']:
                worksheet.merge_cells(start_row=last_row, start_column=start_col, end_row=last_row, end_column=10)
                worksheet.cell(row=last_row, column=start_col).value = row_data['date']
                worksheet.cell(row=last_row, column=start_col).font = openpyxl.styles.Font(bold=True)
                #Left align the date
                worksheet.cell(row=last_row, column=start_col).alignment = openpyxl.styles.Alignment(horizontal='left')
                worksheet.cell(row=last_row, column=start_col).number_format = 'DD-MM-YYYY' 
                worksheet.cell(row=last_row, column=start_col).border = thin_border   
                # very light blue background
                worksheet.cell(row=last_row, column=start_col).fill = openpyxl.styles.PatternFill(start_color='E6F3FF', end_color='E6F3FF', fill_type='solid')            
                prev_date = row_data['date']
                group_changed = True
                last_row = last_row+1
                # print('last+row', last_row)
            if fullname != row_data['fullname'] or group_changed:
                # print('fullname', fullname)
                # last_row = last_row+1
                worksheet.merge_cells(start_row=last_row, start_column=start_col+1, end_row=last_row, end_column=10)
                worksheet.cell(row=last_row, column=start_col + 1).value = row_data['fullname']
                worksheet.cell(row=last_row, column=start_col + 1).font = openpyxl.styles.Font(bold=True)
                worksheet.cell(row=last_row, column=start_col + 1 ).border = thin_border 
                fullname = row_data['fullname']
                last_row = last_row+1
                group_changed = True

            worksheet.cell(row=last_row, column=start_col + 2).value = row_data['sessionid']
            worksheet.cell(row=last_row, column=start_col + 3).value = row_data['starttime']
            worksheet.cell(row=last_row, column=start_col + 4).value = row_data['endtime']
            worksheet.cell(row=last_row, column=start_col + 5).value = row_data['method']
            worksheet.cell(row=last_row, column=start_col + 6).value = row_data['abbrev']
            worksheet.cell(row=last_row, column=start_col + 7).value = row_data['sysamount']
            worksheet.cell(row=last_row, column=start_col + 7).number_format = '#,##0.00'
            worksheet.cell(row=last_row, column=start_col + 8).value = row_data['cashieramount']
            worksheet.cell(row=last_row, column=start_col + 8).number_format = '#,##0.00'
            worksheet.cell(row=last_row, column=start_col + 9).value = row_data['varamount']
            worksheet.cell(row=last_row, column=start_col + 9).number_format = '#,##0.00'

            # Add alternating background color
            if row % 2 == 0:
                for c in range(3,11):
                    worksheet.cell(row=last_row, column=c).fill = openpyxl.styles.PatternFill(start_color=table_color_1, end_color=table_color_1, fill_type='solid')
            else:
                for c in range(3,11):
                    worksheet.cell(row=last_row, column=c).fill = openpyxl.styles.PatternFill(start_color=table_color_2, end_color=table_color_2, fill_type='solid')

            for c in range(3,11):
                worksheet.cell(row=last_row, column=c).border = white_thin_border

            
            # last_row = last_row+1

    # Save the excel file using openpyxl.Workbook.save method
    workbook.save(filename)



def data_to_excel_dashboard(data, filename, start_row, start_col):
    sheetname = 'DASHBOARD'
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
    else:
        #Create a new sheet
        worksheet = workbook.create_sheet(sheetname)

    if len(data) == 0:
        logging.info("No data to add to excel sheet - " + sheetname)
    else:
        # Write the headers using openpyxl.Worksheet.cell method and bold font
        headers = list(data[0].keys())
        for col, header in enumerate(headers):
            worksheet.cell(row=start_row, column=col+start_col).value = get_header_name(header).upper()
            worksheet.cell(row=start_row, column=col+start_col).font = openpyxl.styles.Font(bold=True)

        
        # Write the data using openpyxl.Worksheet.cell method
        for row, row_data in enumerate(data):
            for col, key in enumerate(row_data):
                worksheet.cell(row=row+start_row+1, column=col+start_col).value = row_data[key]
                worksheet.cell(row=row+start_row+1, column=col+start_col).number_format = '#,##0.00'
            # 
            #Add a column total at the bottom of the column
            for col, header in enumerate(headers):
                if col < 1:
                    worksheet.cell(row=len(data)+start_row+1, column=col+start_col).value = "Total"
                    worksheet.cell(row=len(data)+start_row+1, column=col+start_col).font = openpyxl.styles.Font(bold=True)
                    worksheet.cell(row=len(data)+start_row+2, column=col+start_col).value = "Average"
                    worksheet.cell(row=len(data)+start_row+2, column=col+start_col).font = openpyxl.styles.Font(bold=True)
                else:
                    worksheet.cell(row=len(data)+start_row+1, column=col+start_col).value = f"=SUM({colnum_string(col+start_col)}{start_row+1}:{colnum_string(col+start_col)}{len(data)+start_row})"
                    worksheet.cell(row=len(data)+start_row+1, column=col+start_col).font = openpyxl.styles.Font(bold=True)
                    worksheet.cell(row=len(data)+start_row+1, column=col+start_col).number_format = '#,##0.00'
                    worksheet.cell(row=len(data)+start_row+1, column=col+start_col).border = total_border
                    worksheet.cell(row=len(data)+start_row+2, column=col+start_col).value = f"=AVERAGE({colnum_string(col+start_col)}{start_row+1}:{colnum_string(col+start_col)}{len(data)+start_row})"
                    worksheet.cell(row=len(data)+start_row+2, column=col+start_col).font = openpyxl.styles.Font(bold=True)
                    worksheet.cell(row=len(data)+start_row+2, column=col+start_col).number_format = '#,##0.00'
                    worksheet.cell(row=len(data)+start_row+2, column=col+start_col).border = total_border
        format_table = True
        if format_table:
            # Format the table using openpyxl.worksheet.table.Table and TableStyleInfo objects
            # Define the table name and range
            # set table name to a random string to avoid duplicate table names
            table_name = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            table_name = table_name.replace(" ", "_")
            start_column_letter = colnum_string(start_col)
            table_range = f"{start_column_letter}{start_row}:{colnum_string(len(headers)+start_col-1)}{len(data)+3+start_row}"
            # print('table_range', table_range)
        

            # Create a table object with the name and range
            table = openpyxl.worksheet.table.Table(displayName=table_name, ref=table_range)

            # Create a style object with a predefined style name and options
            style = openpyxl.worksheet.table.TableStyleInfo(name="TableStyleMedium9", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)

            # Assign the style to the table object
            table.tableStyleInfo = style

            # Add the table object to the worksheet using ws.add_table method
            worksheet.add_table(table)

        #Resize the columns using openpyxl.worksheet.worksheet.Worksheet.column_dimensions method
        # for c, col in enumerate(worksheet.columns):
        #     max_length = 0
        #     column = col[0].column_letter
        #     for cell in col:
        #         cell.number_format =  get_column_format(headers[c])
        #         try:
        #             if len(str(cell.value)) > max_length:
        #                 max_length = len(str(cell.value))
        #         except:
        #             pass
        #     adjusted_width = (max_length + 2) * 1.2
        #     worksheet.column_dimensions[column].width = adjusted_width

    # Save the excel file using openpyxl.Workbook.save method
    workbook.save(filename) 


        


