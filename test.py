import requests

url = "http://data.phishtank.com/data/online-valid.csv.gz"


resp = requests.get(url)

file1 = open('myfile.gz', 'wb') 
file1.write(resp.content) 
file1.close() 


