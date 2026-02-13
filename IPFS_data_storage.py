import ipfshttpclient
client = ipfshttpclient.connect()
print(client.id())

result = client.add('../hello.txt')

cid = result['Hash']

data = client.cat(cid)

print(data.decode())

