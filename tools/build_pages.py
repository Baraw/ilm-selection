#!/usr/bin/env python3
"""Régénère data/data.js, sitemap.xml, index.html, les pages r/ et collection/ depuis data/*.json.

Usage : python tools/build_pages.py [--check]
--check n'écrit rien et sort en erreur si un fichier n'est plus à jour.
Aucune page n'est supprimée : les dossiers sans fiche sont seulement signalés.
"""
import html, json, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = 'https://ilm.re/selection/'
BASE = '/selection/'
SUFFIX = ' — Ressources islamiques'
VERSION = '5.4'  # seule source : reportée dans les pages et dans sw.js
e = lambda s: html.escape(str(s or ''), quote=True)
dump = lambda o: json.dumps(o, ensure_ascii=False)


def page(path, title, desc, ld, article):
    t, d, url = e(title), e(desc), e(SITE + path)
    ld = dump(ld).replace('<', '\\u003c')
    return f'''<!doctype html><html lang="fr">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{t}</title><meta name="description" content="{d}"><meta name="theme-color" content="#00a6b2"><meta name="color-scheme" content="light dark"><link rel="canonical" href="{url}"><link rel="manifest" href="{BASE}manifest.webmanifest"><link rel="icon" href="{BASE}favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="{BASE}assets/logo.svg"><link rel="apple-touch-icon" href="{BASE}assets/icon-192.png"><meta property="og:type" content="website"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}assets/og-card.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{SITE}assets/og-card.png"><link rel="preconnect" href="https://unpkg.com" crossorigin><link rel="stylesheet" href="https://unpkg.com/mdui@2/mdui.css"><link rel="stylesheet" href="{BASE}assets/app.css?v={VERSION}"><script type="application/ld+json">{ld}</script></head><body><div id="app" class="app-shell"><aside class="desktop-sidebar" id="desktopSidebar"></aside><mdui-navigation-drawer id="mobileNav" modal close-on-esc close-on-overlay-click class="mobile-nav"></mdui-navigation-drawer><div class="main-shell"><header class="topbar" id="topbar"></header><main id="mainContent" class="main-content">{article}</main></div></div><mdui-navigation-drawer id="detailDrawer" placement="right" modal close-on-esc close-on-overlay-click class="detail-drawer"></mdui-navigation-drawer><mdui-navigation-drawer id="filterDrawer" placement="right" modal close-on-esc close-on-overlay-click class="filter-drawer"></mdui-navigation-drawer><mdui-navigation-drawer id="prefsDrawer" placement="right" modal close-on-esc close-on-overlay-click class="prefs-drawer"></mdui-navigation-drawer><script src="https://unpkg.com/mdui@2/mdui.global.js"></script><script src="{BASE}data/data.js"></script><script defer src="{BASE}assets/app.js?v={VERSION}"></script></body></html>
'''


def resource(r):
    links = [('Site Web', r.get('webUrl')), ('Android', r.get('androidUrl')), ('iOS', r.get('iosUrl'))]
    if not any(u for _, u in links):
        links = [('Ouvrir la ressource', r.get('mainUrl'))]
    a = '<article class="seo-fallback">' + f'<p><a href="{BASE}">Annuaire</a> → Ressource</p><h1>{e(r["name"])}</h1>'
    if r.get('author'):
        a += f'<p>{e(r["author"])}</p>'
    a += ''.join(f'<p>{e(r[k])}</p>' for k in ('description', 'details', 'note') if r.get(k)) + '<p>'
    a += ' · '.join(f'<a href="{e(u)}" rel="noopener">{n}</a>' for n, u in links if u) + '</p>'
    for label, key in (('Domaines', 'domains'), ('Fonctions', 'functions')):
        if r.get(key):
            a += f'<p><strong>{label} :</strong> {e(", ".join(r[key]))}</p>'
    path = 'r/' + r['slug'] + '/'
    ld = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': r['name'],
          'description': r['description'], 'url': r['mainUrl'], 'inLanguage': r.get('languages', [])}
    return path, page(path, r['name'] + SUFFIX, r['description'], ld, a + '</article>')


def collection(c):
    path = 'collection/' + c['id'] + '/'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': c['title'],
          'description': c['description'], 'url': SITE + path}
    return path, page(path, c['title'] + SUFFIX, c['description'], ld,
                      f'<article><h1>{e(c["title"])}</h1><p>{e(c["description"])}</p></article>')


def home():
    desc = 'Annuaire de ressources islamiques : Coran, Hadith, arabe, enseignement, bibliothèques et outils. Recherche instantanée et filtres.'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Ressources islamiques', 'description': desc, 'url': SITE}
    return page('', 'Ressources islamiques — Annuaire', desc, ld,
                '<noscript><h1>Ressources islamiques</h1><p>Activez JavaScript pour utiliser la recherche et les filtres.</p></noscript>')


def proposal():
    desc = 'Proposez un site, une application ou un livre à ajouter à l’annuaire. Chaque proposition est vérifiée avant publication.'
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Proposer une ressource', 'description': desc, 'url': SITE + 'proposer/'}
    return page('proposer/', 'Proposer une ressource' + SUFFIX, desc, ld,
                f'<article><h1>Proposer une ressource</h1><p>{e(desc)}</p><noscript><p>Activez JavaScript pour utiliser le formulaire.</p></noscript></article>')


def redirect(target):
    url = e(BASE + target)
    return (f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Page déplacée</title><meta name="robots" content="noindex"><link rel="canonical" href="{e(SITE + target)}">'
            f'<meta http-equiv="refresh" content="0;url={url}"></head><body><p>Cette page a été déplacée. <a href="{url}">Continuer</a></p></body></html>\n')


def sitemap(paths):
    urls = ''.join(f'<url><loc>{SITE}{urllib.parse.quote(p)}</loc><changefreq>weekly</changefreq></url>\n' for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    read = lambda n: json.loads((ROOT / 'data' / n).read_text(encoding='utf-8'))
    rows, cols, moved = read('resources.json'), read('collections.json'), read('redirects.json')
    site = {**read('site.json'), 'version': VERSION}
    slugs = [r['slug'] for r in rows]
    if not rows or len(set(slugs)) != len(slugs):
        sys.exit('Catalogue vide ou slugs en double : rien n’a été écrit.')
    out = {'data/data.js': f'window.RESOURCE_DATA={dump(rows)};\nwindow.COLLECTION_DATA={dump(cols)};\nwindow.SITE={dump(site)};\n'}
    pages = [('', home()), ('proposer/', proposal()), *map(collection, cols), *map(resource, rows)]
    out.update({p + 'index.html': h for p, h in pages})
    out['sitemap.xml'] = sitemap(p for p, _ in pages if p != 'proposer/' or site['proposalEndpoint'])
    for slug, target in moved.items():
        if slug in slugs or (target and target + 'index.html' not in out):
            sys.exit(f'Redirection invalide : {slug} vers {target}')
        out[f'r/{slug}/index.html'] = redirect(target)
    sw = (ROOT / 'sw.js').read_text(encoding='utf-8')
    out['sw.js'], n = re.subn(r"(?m)^const VERSION='[^']*'", f"const VERSION='{VERSION}'", sw)
    if n != 1:
        sys.exit('Numéro de version introuvable dans sw.js.')
    check, stale = '--check' in sys.argv, []
    for name, text in out.items():
        f = ROOT / name
        if not f.exists() or f.read_text(encoding='utf-8') != text:
            stale.append(name)
            if not check:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text, encoding='utf-8', newline='\n')
    orphans = sorted({p.name for p in (ROOT / 'r').iterdir() if p.is_dir()} - set(slugs) - set(moved))
    print(f'{len(rows)} fiches, {len(cols)} collections, {len(stale)} fichier(s) {"à régénérer" if check else "écrits"}')
    if orphans:
        print('Pages sans fiche (non supprimées) :', ', '.join(orphans))
    if stale and check:
        sys.exit(1)


if __name__ == '__main__':
    main()
