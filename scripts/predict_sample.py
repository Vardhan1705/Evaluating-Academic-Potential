import requests, json
url='http://127.0.0.1:8000/api/eap/predict/'
data={'features':[0.2,0.4,0.6,0.2,0.8,0.2]}
resp=requests.post(url, json=data)
print('STATUS', resp.status_code)
print(resp.text)
