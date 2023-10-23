# Import the modules
import os
import sys
import ctypes
import subprocess
import fileinput

# Define the path to the postgresql.conf file
# Change this according to your installation directory
conf_path = r'C:\Program Files\PostgreSQL\10\data\postgresql.conf'
hba_path = r'C:\Program Files\PostgreSQL\10\data\pg_hba.conf'

# Define the new timezone setting
new_timezone = 'Africa/Harare'
windows_timezone = 'South Africa Standard Time'

# Define the name of the postgresql service
service_name = 'postgresql-x64-10'

allow_all_hosts = 'host     all     all     0.0.0.0/0   md5'

# Define the port number
port = 5432

# Define the name of the firewall rule
rule_name = "Allow Melivo Port " + str(port)


def change_windows_timezone():
    # Execute the netsh command to change the time zone
    subprocess.run(["tzutil", "/s",  windows_timezone])

    # Print a message to confirm the change
    print(f"Time zone changed to {new_timezone}")

#Allow incoming connections to the port
def allow_pg_port():
    # Execute the netsh command to add a firewall rule that allows incoming connections to the port
    subprocess.run(["netsh", "advfirewall", "firewall", "add", "rule", 
    "name=" + rule_name, 
    "dir=in", 
    "action=allow", 
    "protocol=TCP", 
    "localport=" + str(port)])

    # Print a message to confirm the rule is added
    print("Firewall rule added: " + rule_name)



# Request for elevation privileges
def elevate():
    # Check if the program is running as administrator
    if ctypes.windll.shell32.IsUserAnAdmin():
        print('Running as administrator')
    else:
        # Try to relaunch the program with administrator rights
        print('Requesting elevation')
        try:
            hinstance = ctypes.windll.shell32.ShellExecuteW(
            None, 'runas', sys.executable, ' '.join(sys.argv), None, 1)
            if hinstance <= 32:
                raise RuntimeError('Error requesting elevation')
            else:
                sys.exit(0) # Exit the current instance
        except Exception as e:
            print(e)
            sys.exit(1) # Exit with error code

# Search for the postgresql.conf file and change the timezone setting
def change_timezone():
    # Check if the file exists and is writable
    if os.path.isfile(conf_path) and os.access(conf_path, os.W_OK):
        print('Found postgresql.conf file')
        # Loop through the lines of the file and replace the timezone setting
        timezone_changed = False
        #Open the file in read mode
        with open(conf_path, 'r') as f:
            lines = f.readlines()
            
        # Loop through the lines
        for i, line in enumerate(lines):
            if line.startswith('timezone'):
                lines[i] = f'timezone = \'{new_timezone}\'\n'
                print(f'Changed timezone to {new_timezone}')
                timezone_changed = True

        # Write the modified lines to the file
        with open(conf_path, 'w') as f:
            f.writelines(lines)
        if not timezone_changed:
            print(f'Timezone {new_timezone} not found in postgresql.conf file')
    else:
        print('Could not find or access postgresql.conf file')
        sys.exit(2) # Exit with error code

#Search for the pg_hba.conf file and change the authentication method
def change_auth():
    # Check if the file exists and is writable
    if os.path.isfile(hba_path) and os.access(hba_path, os.W_OK):
        print('Found pg_hba.conf file')
        # Loop through the lines of the file and replace the timezone setting
        auth_changed = False
        #Open the file in read mode
        with open(hba_path, 'r') as f:
            lines = f.readlines()
        # Check if the authentication method is already set to all hosts
        for line in lines:
            if '0.0.0.0/0' in line:
                print('Authentication method already set to all hosts')
                auth_changed = True
                break
        
        if not auth_changed:
            # Loop through the lines
            for i, line in enumerate(lines):
                if line.startswith('host'):
                    #Insert a new line after the line
                    lines.insert(i+1, allow_all_hosts + '\n')
                    print(f'Changed authentication method to all hosts')
                    auth_changed = True
                    break

        # Write the modified lines to the file
        with open(hba_path, 'w') as f:
            f.writelines(lines)
        if not auth_changed:
            print(f'Authentication method not found in pg_hba.conf file')
    else:
        print('Could not find or access pg_hba.conf file')
        sys.exit(2) # Exit with error code

# Restart the postgresql service
def restart_service():
    # Try to stop and start the service using net command
    print(f'Restarting {service_name} service')
    try:
        subprocess.run(['net', 'stop', service_name], check=True)
        subprocess.run(['net', 'start', service_name], check=True)
        print('Service restarted successfully')
    except Exception as e:
        print(e)
        sys.exit(3) # Exit with error code

# Check if the operating system is windows
if os.name == 'nt':
    # Call the functions in order
    elevate()
    change_auth()
    change_timezone()
    restart_service()
    allow_pg_port()
    change_windows_timezone()
else:
    print('This program is only for Windows')
    sys.exit(4)
