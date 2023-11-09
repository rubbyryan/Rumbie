import json, requests
import logging, os, sys

def send_data(url, data, filename=None):
    logging.info("Sending data to " + url)
    if filename:
        file = open(filename,'rb')
        files = {"file": file}
    else:
        files = None
    # files = None
    try:
        response = requests.post(url=url, data=data, files=files)
        if response.status_code == 200:
            logging.info("Sending data successful")
            return True
        else:
            logging.error("Sending data failed: " + str(response.status_code) + " - " + response.text)
            return False

    except Exception as e:
        logging.error("Sending data failed: " + str(e))
        return False

# send_data('https://notify.co.zw/gw/fwd/analytics', {'data': 'data'}, 'sales2.xlsx')