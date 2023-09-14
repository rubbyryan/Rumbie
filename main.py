# Import the configparser module
import configparser, sys, getopt, os.path, psycopg2, psycopg2.extras
import analytics
import sender
import db

# Create a configparser object
config = configparser.ConfigParser()

db_cursor = None
excel_filename = 'sales.xlsx'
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

if os.path.isfile(path):
    config.read(path)

    host = config.get('database', 'host')
    port = config.get('database', 'port')
    database = config.get('database', 'dbname')
    username = config.get('database', 'user')
    password = config.get('database', 'password')

    url = config.get('url','url')

    

    # Connect to the database
    try:
        conn = psycopg2.connect(
            host=host,
            port=int(port),
            dbname=database,
            user=username,
            password=password
        )
        db_cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        print("Connected to database")
    except psycopg2.Error as e:
        print("I am unable to connect to the database")
        print(e)
        sys.exit(1)

    data = db.get_companydetails(db_cursor)

    profitable_products_data = db.get_most_profitable_products(db_cursor, '2023-06-01', '2023-07-01')
    # Add data to an Excel Sheet
    analytics.data_to_excel_sheet(profitable_products_data, excel_filename, 'Most Profitable Products')


    top_selling_products_data = db.get_top_selling_products(db_cursor, '2023-06-01', '2023-07-01')
    # Add data to an Excel Sheet
    analytics.data_to_excel_sheet(top_selling_products_data, excel_filename, 'Top Selling Products')

    most_popular_categories_data = db.most_popular_categories(db_cursor, '2023-06-01', '2023-07-01')
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(most_popular_categories_data, excel_filename, 'Most Popular Categories')
    
    stock_ageing_data = db.stock_ageing(db_cursor, '2023-06-01', '2023-07-01')
    #Add data to an Excel Sheet
    analytics.data_to_excel_sheet(stock_ageing_data, excel_filename, 'Stock Ageing')
    

    # print(data)
    
    # data['destinations'] = db.get_receipients(db_cursor)
    data["subject"] = "Melivo Analytics"
    sender.send_data(data, excel_filename, url)
    conn.close()
else:
    print('Config File not found', path)
