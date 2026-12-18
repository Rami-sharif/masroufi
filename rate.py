import json,datetime,pathlib,urllib.request,sys
url="https://sp-today.com/currencies"
s=pathlib.Path(sys.argv[1]).read_text() if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=25).read().decode()
s=s.replace(chr(92)+'"','"')
u=json.JSONDecoder().raw_decode(s[s.index('{"code":"USD","slug":"us-dollar"'):])[0]
cities=u['cities']
city='aleppo' if 'aleppo' in cities else 'damascus'
quote=cities[city]
assert 0<quote['buy']<=quote['sell']<100000000
data=dict(value=quote['sell']/100,city='حلب' if city=='aleppo' else 'دمشق',time=int(datetime.datetime.fromisoformat(u['updated_at']).timestamp()*1000),source=url)
path=pathlib.Path('rate.json')
if not path.exists() or json.loads(path.read_text())['time']<data['time']:
 path.write_text(json.dumps(data,ensure_ascii=False)+'\n')
