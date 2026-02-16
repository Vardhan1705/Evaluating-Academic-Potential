import requests
url='http://127.0.0.1:8000/api/eap/datasets/upload/'
files={'file': open(r'C:\Users\danda\Desktop\django\data\sample_dataset.csv','rb')}
resp=requests.post(url, files=files)
print('STATUS', resp.status_code)
print(resp.text)
