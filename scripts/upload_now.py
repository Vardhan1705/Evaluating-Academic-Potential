import requests
import os

url = 'http://127.0.0.1:8000/api/eap/datasets/upload/'
file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_dataset.csv')
file_path = os.path.normpath(file_path)

with open(file_path, 'rb') as f:
    files = {'file': (os.path.basename(file_path), f, 'text/csv')}
    data = {'background': 'false'}
    print('Posting', file_path, 'to', url)
    r = requests.post(url, files=files, data=data)
    print('Status', r.status_code)
    try:
        print(r.json())
    except Exception:
        print(r.text)
