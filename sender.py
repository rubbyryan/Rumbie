import json, requests


def send_data(url, data, filename=None):
    headers = {'Content-Type': 'application/json'}
    data_json = json.dumps(data)
    if filename:
        file = open(filename,'rb')
        files = {"file": file}
    else:
        files = None
    try:
        response = requests.post(url=url, data=data_json, files=files, headers=headers)
        if response.status_code == 200:
            print("Message Sent")
        else:
            print("Failed to send message")
    except Exception as e:
        print("Error: ", e)

