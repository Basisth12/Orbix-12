import json, urllib.request
u='http://localhost:8765/push'
obj={'timestamp':'2026-02-11T10:20:00Z','zone':'Zone A','risk':0.5,'traffic_congestion':0.6,'population':1200}
req=urllib.request.Request(u, data=json.dumps(obj).encode('utf-8'), headers={'Content-Type':'application/json'})
print(urllib.request.urlopen(req).read().decode())
