#!/usr/bin/env python3
"""Export published resources from Notion to data/resources.json.
Run tools/build_pages.py afterwards to rebuild data.js and the pages.
Required env: NOTION_TOKEN. Optional: NOTION_DATA_SOURCE_ID.
No secrets are written to disk.
"""
import os,json,urllib.request,datetime,pathlib,re,unicodedata
TOKEN=os.environ['NOTION_TOKEN']
DS=os.environ['NOTION_DATA_SOURCE_ID']
BASE='https://api.notion.com/v1'
HEAD={'Authorization':'Bearer '+TOKEN,'Notion-Version':'2025-09-03','Content-Type':'application/json'}
def call(path,body):
    req=urllib.request.Request(BASE+path,data=json.dumps(body).encode(),headers=HEAD,method='POST')
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
def title(p):return ''.join(x.get('plain_text','') for x in p.get('title',[]))
def rich(p):return ''.join(x.get('plain_text','') for x in p.get('rich_text',[]))
def multi(p):return [x['name'] for x in p.get('multi_select',[])]
def sel(p):return (p.get('select') or {}).get('name','')
def url(p):return p.get('url') or ''
root=pathlib.Path(__file__).resolve().parents[1]
try:
    old=json.loads((root/'data/resources.json').read_text(encoding='utf-8'))
except Exception:
    old=[]
# localIcon n'existe pas dans Notion : l'export le conserve.
# Les slugs publics historiques diffèrent de ceux de Notion : les retrouver par l'adresse principale.
old_by_url={x['mainUrl']:x for x in old if x.get('mainUrl')}
def slugify(s):
    s=unicodedata.normalize('NFKD',s)
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'[^\w\s-]','',s.lower(),flags=re.UNICODE)
    return re.sub(r'[\s_]+','-',s).strip('-')[:100]
rows=[]; cursor=None
while True:
    body={'page_size':100,'filter':{'property':'Statut','select':{'equals':'Publié'}}}
    if cursor: body['start_cursor']=cursor
    data=call(f'/data_sources/{DS}/query',body)
    for pg in data.get('results',[]):
        p=pg['properties']
        name=title(p.get('Nom',{})); known=old_by_url.get(url(p.get('URL principale',{})),{}); slug=known.get('slug') or rich(p.get('Slug',{})) or slugify(name)
        rows.append({'name':name,'slug':slug,'localIcon':known.get('localIcon',''),'details':rich(p.get('Description détaillée',{})),'note':rich(p.get('À savoir',{})),'practical':multi(p.get('Pratique',{})),'mainUrl':url(p.get('URL principale',{})),'webUrl':url(p.get('URL Web',{})),'androidUrl':url(p.get('URL Android',{})),'iosUrl':url(p.get('URL iOS',{})),'description':rich(p.get('Description courte',{})),'author':rich(p.get('Auteur / organisme',{})),'domains':multi(p.get('Domaines',{})),'functions':multi(p.get('Fonctions',{})),'uses':multi(p.get('Usages',{})),'audience':multi(p.get('Public',{})),'languages':multi(p.get('Langues',{})),'platforms':multi(p.get('Plateformes',{})),'level':sel(p.get('Niveau',{})),'access':sel(p.get('Accès',{})),'ai':sel(p.get('IA',{})),'reliability':sel(p.get('Fiabilité',{})),'selected':bool(p.get('Ma sélection',{}).get('checkbox')),'reunion':multi(p.get('Lien Réunion',{})),'keywords':[x.strip() for x in rich(p.get('Mots-clés',{})).split(',') if x.strip()]})
    if not data.get('has_more'):break
    cursor=data.get('next_cursor')
(root/'data/resources.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Exported {len(rows)} published resources at {datetime.datetime.now().isoformat()}')
new=[r['slug'] for r in rows if r['slug'] not in {x.get('slug') for x in old}]
if new:print('Slugs absents du site, à contrôler avant de construire les pages :',', '.join(new))
