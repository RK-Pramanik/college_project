import urllib.request
paths=['/','/foods/','/login/','/order-success/','/admin/']
for p in paths:
    url='http://127.0.0.1:8000'+p
    try:
        r=urllib.request.urlopen(url, timeout=5)
        content=r.read(400).decode('utf-8',errors='replace').replace('\n',' ')
        print(p, r.getcode(), content[:200])
    except Exception as e:
        print(p, 'ERROR', str(e))
