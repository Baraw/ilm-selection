#!/usr/bin/env python3
"""Check resource URLs without changing Notion. Outputs tools/link-report.json."""
import json, pathlib, urllib.request, urllib.error, concurrent.futures, datetime
root=pathlib.Path(__file__).resolve().parents[1]
rows=json.loads((root/'data/resources.json').read_text(encoding='utf-8'))
def check(r):
    url=r.get('mainUrl') or r.get('webUrl') or r.get('androidUrl') or r.get('iosUrl')
    if not url:return {'name':r.get('name'),'url':'','status':'missing'}
    req=urllib.request.Request(url,method='HEAD',headers={'User-Agent':'Mozilla/5.0 ResourceDirectoryLinkCheck/1.0'})
    try:
        with urllib.request.urlopen(req,timeout=12) as resp:return {'name':r.get('name'),'url':url,'status':resp.status,'final':resp.geturl()}
    except urllib.error.HTTPError as e:return {'name':r.get('name'),'url':url,'status':e.code}
    except Exception as e:return {'name':r.get('name'),'url':url,'status':'error','error':str(e)[:180]}
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex: report=list(ex.map(check,rows))
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':report}
(root/'tools/link-report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('checked',len(report),'resources; issues',sum(1 for x in report if x['status'] not in range(200,400) if isinstance(x['status'],int)))
