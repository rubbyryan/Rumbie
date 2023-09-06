# Import the configparser module
import configparser, sys, getopt, os.path, psycopg2, psycopg2.extras
import analytics
import sender
import db

# Create a configparser object
config = configparser.ConfigParser()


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

    url = config.get('url')

    db_cursor = None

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
    except psycopg2.Error as e:
        print("I am unable to connect to the database")
        print(e)
        sys.exit(1)

    filename = analytics.get_excel_file(db_cursor)
    data = db.get_companydetails(db_cursor)
    data['destinations'] = db.get_receipients(db_cursor)
    data["subject"] = "Melivo Analytics"
    sender.send_data(data, filename, url)
    conn.close()
else:
    print('Config File not found', path)
