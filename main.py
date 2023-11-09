# Import the configparser module
import configparser, sys, getopt, os.path, psycopg2, psycopg2.extras
import shutil
import analytics
import sender
import db
import os
import logging
import datetime
import time
logging.basicConfig(format='%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
    datefmt='%Y-%m-%d:%H:%M:%S',
    level=logging.DEBUG)

# Check if the operating system is windows
if os.name == "nt":
    import winreg

# Create a configparser object
config = configparser.ConfigParser()

db_cursor = None
excel_filename = 'sales2.xlsx'
# excel_filename = 'session_summary.xlsx'
#end_date = yersterday
end_date = (datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')

currencyid = 1
reg_key_found = False

# subtract 3 months from end date as isodate string
start_date = (datetime.datetime.strptime(end_date, '%Y-%m-%d') - datetime.timedelta(days=90)).strftime('%Y-%m-%d')
db_name = None
db_host = None
db_port = None
db_user = None
db_pass = None
url = 'https://notify.co.zw/gw/fwd/analytics'
# Get commandline arguments
args = sys.argv[1:]
path = None
if args:
    opts, args = getopt.getopt(args,"c:",["config="])
    for opt, arg in opts:
        if opt in ("-c", "--config"):
            path = arg
    if not path and args:
        path = args[0]

if path is None:
    script_directory = os.path.dirname(os.path.abspath(sys.argv[0]))
    path = script_directory + '/config.ini'
# Read the configuration file

# Check if the operating system is windows
if os.name == "nt":
    # Create MelivoBackups folder if it does not exist
    if not os.path.exists(r"C:\MelivoBackups"):
        os.makedirs(r"C:\MelivoBackups")
    # if excel_filename exists copy it to melivobackups
    if os.path.isfile(excel_filename):
        shutil.copy(excel_filename, r"C:\MelivoBackups")
    excel_filename = r"C:\MelivoBackups\sales2.xlsx"
	# Define the values to read
    values = ["dbName", "dbHost", "dbPort", "dbPass", "dbUser"]

	# Define the registry path
    reg_path = r"Software\Elenoc Systems\POSAdmin\Company1"

    logging.info("Reading registry key")

	# Open the registry key using winreg.OpenKey method
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
		# Loop through the values to read
        db_name = winreg.QueryValueEx(reg_key, "dbName")[0]
        db_host = winreg.QueryValueEx(reg_key, "dbHost")[0]
        db_port = winreg.QueryValueEx(reg_key, "dbPort")[0]
        db_user = winreg.QueryValueEx(reg_key, "dbUser")[0]
        db_pass = 'pg554dm1n@Melivo.com001'
        currencyid = winreg.QueryValueEx(reg_key, "currencyid")[0] or 1
        reg_key_found = True
		# Close the registry key using winreg.CloseKey method
        winreg.CloseKey(reg_key)
    except FileNotFoundError:
        logging.info("The registry key does not exist.")

if os.path.isfile(path) and not reg_key_found:
    logging.info("Reading configuration file")
    config.read(path)

    db_host = config.get('database', 'host')
    db_port = config.get('database', 'port')
    db_name = config.get('database', 'dbname')
    db_user = config.get('database', 'user')
    db_pass = config.get('database', 'password')
    currencyid = int(config.get('database', 'currencyid'))
    if not currencyid:
        currencyid = 1

    url = config.get('url','url') or  url

    
if db_host and db_port and db_name and db_user and db_pass:
    # Connect to the database
    try:
        logging.info("Connecting to database: " + str(db_host) + ":" + str(db_port) + "/" + str(db_name))
        conn = psycopg2.connect(
            host=db_host,
            port=int(db_port),
            dbname=db_name,
            user=db_user,
            password=db_pass
        )
        conn.autocommit = True
        db_cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        logging.info("Connected to database")
    except psycopg2.Error as e:
        logging.error("Unable to connect to database")
        print(e)
        sys.exit(1)


     #Get Sessions Summary
    sessions_summary = db.get_session_summary(db_cursor, start_date, end_date, currencyid)
    # Add grouped summary data to an Excel Sheet
    analytics.session_summary_data_to_excel_sheet(sessions_summary, excel_filename, 'Grouped Summary')
    # #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(sessions_summary, excel_filename, 'Sessions Summary')

    #Get profitable products
    profitable_products_data = db.get_most_profitable_products(db_cursor, start_date, end_date, currencyid)
    # Add data to an Excel Sheet
    analytics.data_to_excel_sheet(profitable_products_data, excel_filename, 'Most Profitable Products')

    #Get top selling products
    top_selling_products_data = db.get_top_selling_products(db_cursor, start_date, end_date, currencyid)
    # Add data to an Excel Sheet
    analytics.data_to_excel_sheet(top_selling_products_data, excel_filename, 'Top Selling Products')

    #Get most popular product categories
    most_popular_categories_data = db.most_popular_categories(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(most_popular_categories_data, excel_filename, 'Most Popular Categories')
    
    #Get Stock Aging information
    stock_ageing_data = db.stock_ageing(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(stock_ageing_data, excel_filename, 'Stock Ageing')

    #get reordering information
    reordering_data = db.get_reordering_info(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(reordering_data, excel_filename, 'Reordering Information')

    #Get Total Sales by Currency
    total_sales_by_currency = db.get_total_sales_by_currency(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(total_sales_by_currency, excel_filename, 'Total Sales by Currency')
    
    #Get Sales by Month
    sales_by_month = db.get_sales_by_month(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(sales_by_month, excel_filename, 'Sales by Month')
    
    #Get Sales by Day
    sales_by_day = db.get_sales_by_day(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(sales_by_day, excel_filename, 'Sales by Day')

    #Get Sales by Product
    sales_by_product = db.get_sales_by_product(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(sales_by_product, excel_filename, 'Sales by Product')

    #Get Products Sold Today
    products_sold_today = db.get_products_sold_today(db_cursor, start_date, end_date, currencyid)
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(products_sold_today, excel_filename, 'Products Sold Today')

    #Get Pivoted Sessions
    pivoted_sessions = db.get_session_preview(db_cursor, start_date, end_date, currencyid)

    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(pivoted_sessions, excel_filename, 'CashUps')
    # 
    


    co_data = db.get_companydetails(db_cursor)
    co_data['start_date'] = start_date
    co_data['end_date'] = end_date
    analytics.data_to_excel_sheet([co_data], excel_filename, 'Company Details')

    # print(data)
    data = db.get_companydetails(db_cursor)
    data['destinations'] = db.get_receipients(db_cursor)
    data["subject"] = "Melivo Analytics - " + data['companyname']
    data["message"] = """
           <p> Dear Sir/ Madam,</p>

        <p> We are delighted to present to you the sales analytics report for your shop's performance in the last period. The report contains valuable insights which we believe you'll find informative.</p>

       <p> Please find the attached report in Excel format. I hope you find it useful and informative. If you have any questions or feedback, please do not hesitate to contact us. </p>

       <p> Thank you for your continued trust and cooperation.</p>

       <p> Yours sincerely,</p>

      <p> Melivo Analytics Team</p>

        """
    # Try to send the data
    data_sent = sender.send_data(url, data, excel_filename)
    # If it fails retry in incremental intervals from 5 minutes to 1 hour
    if not data_sent:
        for i in range(1, 15):
            logging.info("Retrying in " + str(i * 5) + " minutes")
            time.sleep(i * 5 * 60)
            data_sent = sender.send_data(url, data, excel_filename)
            if data_sent:
                break
    
    conn.close()
else:
    logging.error("Unable to read configuration file")
    sys.exit(1)
