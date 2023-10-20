import clr
clr.AddReference("dlls/RevmaxAPI")
from RevmaxAPI import Revmaxlib

# Import the configparser module
import configparser, sys, getopt, os.path, psycopg2, psycopg2.extras
import os
import logging
import time, xmltodict
logging.basicConfig(format='%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
    datefmt='%Y-%m-%d:%H:%M:%S',
    level=logging.DEBUG)

# Check if the operating system is windows
if os.name == "nt":
    import winreg

# Create a configparser object
config = configparser.ConfigParser()

db_cursor = None
db_name = None
db_host = None
db_port = None
db_user = None
db_pass = None
processing = False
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
    logging.info("Reading windows registry")
	# Define the values to read
    values = ["dbName", "dbHost", "dbPort", "dbPass", "dbUser"]

	# Define the registry path
    reg_path = r"Software\Elenoc Systems\POSAdmin\Company1"

	# Open the registry key using winreg.OpenKey method
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
		# Loop through the values to read
        db_name = winreg.QueryValueEx(reg_key, "dbName")[0]
        db_host = winreg.QueryValueEx(reg_key, "dbHost")[0]
        db_port = winreg.QueryValueEx(reg_key, "dbPort")[0]
        db_user = winreg.QueryValueEx(reg_key, "dbUser")[0]
        db_pass = winreg.QueryValueEx(reg_key, "dbPass")[0]

		# Close the registry key using winreg.CloseKey method
        winreg.CloseKey(reg_key)
    except FileNotFoundError:
        print("The registry key does not exist.")

elif os.path.isfile(path):
    logging.info("Reading configuration file")
    config.read(path)

    db_host = config.get('database', 'host')
    db_port = config.get('database', 'port')
    db_name = config.get('database', 'dbname')
    db_user = config.get('database', 'user')
    db_pass = config.get('database', 'password')

    url = config.get('url','url')

    
if db_host and db_port and db_name and db_user:
    db_pass = 'pg554dm1n@Melivo.com001'
    # Connect to the database
    try:
        conn = psycopg2.connect(
            host=db_host,
            port=int(db_port),
            dbname=db_name,
            user=db_user,
            password=db_pass
        )
        conn.autocommit = True
        db_cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        logging.info("Connected to database: " + db_name + " on host: " + db_host + " port: " + str(db_port))
    except psycopg2.Error as e:
        logging.error("Unable to connect to database:" + db_name + " on host: " + db_host + " port: " + str(db_port))
        print(e)
        sys.exit(1)

    def get_last_sale(db_cursor):
        if db_cursor:
            db_cursor.execute("ALTER TABLE sales ADD COLUMN IF NOT EXISTS signature text;")
            sql = """SELECT saleid, currencyid FROM sales WHERE salestate='complete' AND signature IS NULL ORDER BY saledate LIMIT 1"""
            db_cursor.execute(sql)
            saleid = db_cursor.fetchone()
            if saleid is None:
                logging.info("No sales to process")
                return None
            else:
                return saleid['saleid'], saleid['currencyid']

    def process_transaction(db_cursor, saleid, currencyid):
        global processing
        if db_cursor and saleid and not processing:
            processing = True
            try:
                if currencyid == 1:
                    salestable = "saleviewstd"
                    itemstable = "receiptviewstd"
                else:
                    salestable = "saleview"
                    itemstable = "receiptview"
                sql2 = """SELECT saleid, tableid, tablename, fileno, resourceid, resourcename, currencyid, totalinterest, orderno, returned, taxinvoice, documentno, customerid, saledate, tender, changed, saletotal, sessionid, cashamount, chequeamount, voucheramount, accountamount, operatorid, salestate, vat, subtotal, discount, departmentid, accountname, accountid, fullname, departmentname, abbrev
                        FROM %s WHERE saleid = '%s'""" % (salestable,saleid)
                db_cursor.execute(sql2)
                sale = db_cursor.fetchone()

                INVOICEBASECURRENCY = sale['abbrev']
                BRANCHNAME = "Test Branch"
                INVOICENUMBER = sale['saleid']
                CUSTOMERNAME = sale['accountname']
                CUSTOMERVATNUMBER = ""
                CUSTOMERADDRESS = ""
                CUSTOMERTELEPHONENUMBER = ""
                CUSTOMERBPN = ""
                INVOICEAMOUNT = str(sale['saletotal'])
                INVOICETAXAMOUNT = str(sale['vat']/100)
                CASHIER = sale['fullname']
                INVOICECOMMENT = ""

                sql3 = """SELECT prod, saleid, itemno, productcode, unitprice, quantity, discount, vat, price, saledetailsid, departmentid, avecostprice, latecostprice, hicostprice, returned, ordered, serialno, description, symbol
                        FROM %s WHERE saleid = '%s'""" % (itemstable,saleid)
                db_cursor.execute(sql3)
                items = db_cursor.fetchall()
                ITEMSXML = """
                        <ITEMS> """
                for item in items:
                    ITEMSXML += """<ITEM>
                                <HH>1</HH>
                                <ITEMCODE>%s</ITEMCODE>
                                <ITEMNAME1>%s</ITEMNAME1>
                                <ITEMNAME2>%s</ITEMNAME2>
                                <QTY>%s</QTY>
                                <PRICE>%s</PRICE>
                                <AMT>%s</AMT>
                                <TAX>%s</TAX>
                                <TAXR>%s</TAXR>
                            </ITEM>
                        """ % (item['productcode'], item['description'], item['description'], item['quantity'], item['unitprice'], item['price'], item['vat']/100, item['vat']/100)
                ITEMSXML += """</ITEMS>"""
                
                CurrenciesXML = """
                    <CurrenciesReceived>
                        <Currency>
                            <Name>USD</Name>
                            <Amount>1.00</Amount>
                            <Rate>1</Rate>
                        </Currency>                  
                    </CurrenciesReceived>"""

                myrevmax = Revmaxlib()
                revresponse = myrevmax.TransactM(INVOICEBASECURRENCY, BRANCHNAME, 
                INVOICENUMBER, CUSTOMERNAME, CUSTOMERVATNUMBER, CUSTOMERADDRESS, 
                CUSTOMERTELEPHONENUMBER, CUSTOMERBPN, INVOICEAMOUNT, INVOICETAXAMOUNT, "01", 
                CASHIER, INVOICECOMMENT, ITEMSXML, CurrenciesXML)

                print(revresponse)
                #Convert xml response to dict
                res = xmltodict.parse(revresponse)

            except psycopg2.Error as e:
                logging.error("Unable to process sale: " + str(saleid))
                print(e)
            processing = False

    # Get saleid every 5 seconds
    while not processing:
        saleid, currencyid = get_last_sale(db_cursor)
        if saleid is not None:
            process_transaction(db_cursor, saleid, currencyid)
        time.sleep(5)
    # Process saleid
