from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen, Request
import time

def probe(host, marker):
    for attempt in range(2):
        try:
            with urlopen(Request('https://'+host+'/', headers={'User-Agent':'CormakStatus/1.0'}),timeout=15) as r:
                if r.status == 200 and r.url == 'https://'+host+'/' and marker in r.read(500000):
                    return 'OK'
        except OSError:
            pass
        if not attempt:
            time.sleep(10)
    return 'FAIL'

a=probe('cormak.app',b'<title>Cormak')
b=probe('app.cormak.app',b'id="root"')
now=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
folder=Path('history')
folder.mkdir(exist_ok=True)
with (folder/(now[:7]+'.csv')).open('a') as f:
    f.write(f'{now},{a},{b}\n')
rows=[line.split(',') for file in sorted(folder.glob('*.csv')) for line in file.read_text().splitlines()]
events=[]
lines=['# Cormak · Service status / Статус сервиса','',f'Last sample / Последняя проверка **{now}**','',
'Endpoint | Latest / Сейчас | Successful checks / Успешные проверки (last 96 samples)','---|---|---']
for i,host in enumerate(['cormak.app','app.cormak.app'],1):
    sample=rows[-96:]
    ok=sum(row[i]=='OK' for row in sample)
    lines.append(f'{host} | {rows[-1][i]} | {ok}/{len(sample)} ({100*ok/len(sample):.2f}%)')
    prev='OK'
    for row in rows:
        if row[i]!=prev:
            events.append(f'{row[0]} · {host} · '+('Recovery / Восстановление' if prev=='FAIL' else 'Failed check / Сбой проверки'))
        prev=row[i]
lines+=['','## Incident history / История инцидентов','',f'Since / С {rows[0][0]}','']
lines+=['- '+event for event in sorted(events,reverse=True)[:50]] or ['No failed samples recorded / Сбоев при проверках не зафиксировано.']
lines+=['','[All samples / Все замеры](history) · [GitHub Actions](https://github.com/ecabpro-sudo/cormak-status/actions/workflows/check.yml)','',
'GitHub runners request each home page every 15 minutes on a best-effort schedule. OK requires HTTPS, HTTP 200 and a page marker. One retry after 10 seconds. Failures reflect this network location. Gaps are unknown. No login, payment or generation checks.','',
'Проверки с серверов GitHub запланированы каждые 15 минут. Возможны задержки. Проверяем HTTPS, код 200 и признак нужной страницы. При ошибке повторяем через 10 секунд. Сбой виден из точки проверки. Пропуски не учитываются. Вход, платежи и генерацию не проверяем.','',
'Support / Поддержка · support@cormak.app']
Path('README.md').write_text('\n'.join(lines)+'\n')
