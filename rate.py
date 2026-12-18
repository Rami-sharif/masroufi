"""Publish only the USD/SYP selling rate, never credentials or response bodies."""
import datetime as dt
import json
import math
import os
from pathlib import Path
import re
import subprocess

def request():
    key = os.environ.pop('SP_TODAY_KEY', '')
    if not re.fullmatch(r'[A-Za-z0-9._-]{16,160}', key):
        raise SystemExit('Missing or invalid Actions secret')
    resp = subprocess.run(
        ['curl', '--silent', '--show-error', '--fail', '--max-time', '30',
         '--header', 'Accept: application/json', '--config', '-',
         'https://api-v2.sp-today.com/api/v1/currencies'],
        input=f'header = "X-API-Key: {key}"\n', text=True, capture_output=True)
    if resp.returncode:
        raise SystemExit('SP Today request failed. Keeping last quote.')
    return json.loads(resp.stdout)

def extract(response,now):
    if response.get('ok') is not True:
        raise ValueError('API returned an error')
    usd = next(c for c in response['data']['currencies'] if c['code']=='USD')
    cities = usd['cities']
    slug = 'aleppo' if 'aleppo' in cities else 'damascus'
    quote = cities[slug]
    sell, buy = float(quote['sell']),float(quote['buy'])
    stamp = dt.datetime.fromisoformat(usd['updated_at'])
    if stamp.tzinfo is None or stamp>now+dt.timedelta(minutes=5) or not 0<buy<=sell<1e8:
        raise ValueError('Unexpected exchange rate or date')
    return dict(value=round(sell/100,4),city='حلب' if slug=='aleppo' else 'سوريا - عام',
                time=int(stamp.timestamp()*1000),checked=int(now.timestamp()*1000),
                source='https://sp-today.com/currencies')

if __name__=='__main__':
    data=extract(request(),dt.datetime.now(dt.timezone.utc))
    file=Path('rate.json')
    if file.exists() and json.loads(file.read_text())['time']>data['time']:
        raise SystemExit('Declining stale quote')
    file.write_text(json.dumps(data,ensure_ascii=False)+'\n')
