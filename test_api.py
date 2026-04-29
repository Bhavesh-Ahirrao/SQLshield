import requests
import sys

r = requests.get('http://localhost:8000/search/vulnerable', params={'q': "' OR 1=1 --"})
data = r.json()
print("Vulnerable products len:", len(data.get('products', [])))
print("Vulnerable query:", data.get('query_executed'))

r2 = requests.get('http://localhost:8000/search/secure', params={'q': "' OR 1=1 --"})
data2 = r2.json()
print("Secure products len:", len(data2.get('products', [])))
