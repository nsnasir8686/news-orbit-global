#!/usr/bin/env python3
"""News Orbit Global static site builder — English news portal.
Reads data.json (articles: slug, headline, category, date, image, summary, body[]),
writes index.html + news/<slug>.html. Format unchanged for cron additions."""
import json, html, os, urllib.parse
BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(BASE, 'data.json'), encoding='utf-8'))
arts = data['articles']
SITE = 'https://news-orbit-global.vercel.app'

CATS = [('Latest','latest'),('World','world'),('USA','usa'),('Politics','politics'),
        ('Business','business'),('Technology','technology')]
SECMAP = {'World':'world','USA':'usa','Politics':'politics','Business':'business','Technology':'technology'}

CSS = """
:root{--red:#ff3355;--darkred:#081940;--ink:#f2f6ff;--mut:#b9c7dd;--bg:#06122e;--card:#0d2450;--line:#23406e;--nav:#081940;--cyan:#00cfff;--yellow:#ffd200}
body.dark{--ink:#f2f6ff;--mut:#b9c7dd;--bg:#040b20;--card:#0a1c40;--line:#1d3560;--nav:#081940}
*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;background:linear-gradient(180deg,#081940 0%,#06122e 320px,#050f28 100%);color:var(--ink)}
a{color:inherit;text-decoration:none}
.topbar{background:#081940;color:#eee;font-size:13px}
.topbar .wrap{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:6px 14px}
.wrap{max-width:1180px;margin:auto;padding:0 14px}
.iconbtn{background:none;border:1px solid #555;color:#eee;border-radius:20px;padding:2px 12px;cursor:pointer;font-family:inherit}
.masthead{background:linear-gradient(90deg,#081940,#0d2a5e);border-bottom:1px solid var(--line)}
.masthead .wrap{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:14px}
.brand{display:flex;align-items:center;gap:12px}
.brand img{height:64px;width:64px;border-radius:50%;object-fit:cover}
.brand h1{margin:0;font-size:34px;line-height:1;color:#fff;white-space:nowrap;font-weight:700;letter-spacing:.5px}
.brand .tag{color:var(--mut);font-size:14px}
.searchbox{display:flex;gap:0}
.searchbox input{padding:9px 14px;border:1px solid var(--line);border-radius:22px 0 0 22px;background:var(--bg);color:var(--ink);font-family:inherit;width:200px;outline:none}
.searchbox button{background:#0b5ed7;color:#fff;border:none;padding:9px 16px;border-radius:0 22px 22px 0;cursor:pointer;font-size:15px}
nav.mainnav{background:#081940;position:sticky;top:0;z-index:20;box-shadow:0 2px 8px #0003}
nav.mainnav .wrap{display:flex;overflow-x:auto;padding:0 6px;scrollbar-width:none}
nav.mainnav a{color:#fff;padding:12px 15px;font-weight:600;white-space:nowrap;font-size:16px}
nav.mainnav a:hover{background:var(--cyan);color:#081940}
.ticker{background:#0d2450;border-bottom:1px solid var(--line);overflow:hidden;display:flex;align-items:center}
.ticker b{background:var(--red);position:relative;z-index:2;flex:none;letter-spacing:1px;color:#fff;padding:7px 14px;white-space:nowrap;font-size:14px}
.ticker .track{white-space:nowrap;animation:tick 60s linear infinite;padding-left:20px}
.ticker .track a{margin-right:44px;font-size:15px}
.ticker .track a:hover{color:var(--red)}
@keyframes tick{from{transform:translateX(0)}to{transform:translateX(-50%)}}
main{max-width:1180px;margin:auto;padding:20px 14px 10px}
.leadgrid{display:grid;grid-template-columns:2fr 1fr;gap:18px;margin-bottom:8px}
.hero{display:block;background:var(--card);border-radius:10px;overflow:hidden;box-shadow:0 1px 5px #0002}
.hero img{width:100%;height:400px;object-fit:cover;display:block}
.hero .pad{padding:16px 18px}.hero h2{margin:4px 0 8px;font-size:30px;line-height:1.35}
.hero:hover h2,.card:hover h3,.sideitem:hover h4{color:var(--red)}
.side{background:var(--card);border-radius:10px;padding:14px 16px;box-shadow:0 1px 5px #0002}
.side h3.sect{margin:0 0 10px;color:var(--red);border-bottom:2px solid var(--red);padding-bottom:6px;font-size:19px}
.sideitem{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}
.sideitem:last-child{border-bottom:none}
.sideitem img{width:86px;height:62px;object-fit:cover;border-radius:6px;flex:none}
.sideitem h4{margin:0;font-size:16px;line-height:1.4;font-weight:600}
h2.sect{font-size:24px;margin:30px 0 14px;border-left:5px solid var(--red);padding-left:10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}
.card{background:var(--card);border-radius:10px;overflow:hidden;box-shadow:0 1px 5px #0002;display:block}
.card img{width:100%;height:175px;object-fit:cover;display:block}
.card .pad{padding:12px 14px}.card h3{margin:3px 0 7px;font-size:18px;line-height:1.45}
.meta{color:var(--mut);font-size:13px}.cat{color:var(--red);font-weight:700;font-size:13px}
.empty{color:var(--mut);background:var(--card);border:1px dashed var(--line);border-radius:10px;padding:22px;text-align:center}
article{background:var(--card);border-radius:10px;padding:26px;box-shadow:0 1px 5px #0002;max-width:820px;margin:auto}
article h1{font-size:32px;line-height:1.4;margin:6px 0 10px}
article img.main{width:100%;border-radius:8px;margin:14px 0}
article video.main{width:100%;max-height:640px;background:#000;border-radius:8px;margin:14px 0}
.playbadge{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:52px;color:#fff;text-shadow:0 2px 10px #000a}
.card .thumb{position:relative}.card .thumb img{width:100%;height:175px;object-fit:cover;display:block}
article p{font-size:18px;line-height:1.9}
.share{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}
.share a,.share button{border:none;cursor:pointer;color:#fff;padding:8px 16px;border-radius:22px;font-family:inherit;font-size:14px;font-weight:600}
.sh-fb{background:#1877f2}.sh-wa{background:#25d366}.sh-x{background:#000}.sh-cp{background:#555}
footer{background:#081940;color:#ccc;margin-top:40px}
footer .cols{max-width:1180px;margin:auto;display:grid;grid-template-columns:2fr 1fr 1fr;gap:24px;padding:34px 14px}
footer h4{color:#fff;margin:0 0 10px}footer a{display:block;padding:3px 0;color:#bbb}footer a:hover{color:#fff}
.copy{border-top:1px solid #333;text-align:center;padding:14px;font-size:14px;color:#999}
#noresult{display:none;text-align:center;color:var(--mut);padding:30px}
@media(max-width:820px){.leadgrid{grid-template-columns:1fr}.hero img{height:240px}.hero h2{font-size:23px}
.brand h1{font-size:21px}.brand .tag{font-size:12px}.brand img{height:48px;width:48px}.searchbox input{width:110px}
footer .cols{grid-template-columns:1fr}article{padding:18px}article h1{font-size:25px}article p{font-size:17px}}
"""

JS = """
<script>
(function(){var d=localStorage.getItem('nog-dark');if(d==='1')document.body.classList.add('dark');
var b=document.getElementById('darkbtn');function lbl(){b.textContent=document.body.classList.contains('dark')?'☀️ Light':'🌙 Dark'}lbl();
b.onclick=function(){document.body.classList.toggle('dark');localStorage.setItem('nog-dark',document.body.classList.contains('dark')?'1':'0');lbl()};
document.getElementById('today').textContent=new Date().toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric',timeZone:'America/New_York'})+' | New York';
var inp=document.getElementById('q');
function search(){var q=inp.value.trim();var cards=document.querySelectorAll('[data-search]');var found=0;
cards.forEach(function(c){var hit=!q||c.getAttribute('data-search').indexOf(q)>-1;c.style.display=hit?'':'none';if(hit)found++});
var nr=document.getElementById('noresult');if(nr)nr.style.display=(q&&!found)?'block':'none';
if(q)document.getElementById('latest').scrollIntoView({behavior:'smooth'})}
inp.addEventListener('input',search);
document.getElementById('qbtn').onclick=search;
})();
function copyLink(btn){navigator.clipboard.writeText(location.href).then(function(){btn.textContent='✅ Copied'})}
</script>
"""

def esc(s): return html.escape(str(s))

def nav(root):
    return ''.join(f'<a href="{root}index.html#{i}">{n}</a>' for n, i in CATS)

def page(title, body, root='', desc=None, ogimg=None, url=None):
    desc = desc or 'News Orbit Global — Breaking news from around the world. USA, world politics, business and technology, verified every day. News in your orbit.'
    # Free visitor analytics (added 2026-12-14 at Nasir's request):
    # 1) Vercel Web Analytics script (counts once enabled in Vercel dashboard)
    # 2) hitscounter.dev badge per page URL (no signup; shows today/total views)
    page_url = url or SITE + '/'
    counter = ('https://hitscounter.dev/api/hit?url='
               + urllib.parse.quote(page_url, safe='')
               + '&label=views&color=081940')
    og = ''
    if ogimg: og += f'<meta property="og:image" content="{SITE}/{ogimg}">'
    if url: og += f'<meta property="og:url" content="{url}">'
    ticker = ''.join(f'<a href="{root}news/{a["slug"]}.html">🔴 {esc(a["headline"])}</a>' for a in arts[:8])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | News Orbit Global</title>
<meta name="description" content="{esc(desc[:200])}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc[:200])}">{og}
<link rel="icon" href="{root}images/logo.jpg">

<style>{CSS}</style></head><body>
<div class="topbar"><div class="wrap"><span id="today"></span>
<span><button class="iconbtn" id="darkbtn">🌙 Dark</button></span></div></div>
<header class="masthead"><div class="wrap">
<a class="brand" href="{root}index.html"><img src="{root}images/logo.jpg" alt="News Orbit Global">
<span><h1>NEWS ORBIT <span style="color:#c8102e">GLOBAL</span></h1><span class="tag">News in your orbit</span></span></a>
<div class="searchbox"><input id="q" type="search" placeholder="Search news..."><button id="qbtn" aria-label="Search">🔍</button></div>
</div></header>
<nav class="mainnav"><div class="wrap">{nav(root)}</div></nav>
<div class="ticker"><b>BREAKING</b><div class="track">{ticker}{ticker}</div></div>
<main>{body}</main>
<footer><div class="cols">
<div><img src="{root}images/logo.jpg" alt="News Orbit Global" style="height:72px;width:72px;border-radius:50%;object-fit:cover"><h4>News Orbit Global</h4><p>Breaking news from around the world. USA, world politics, business and technology — verified updates every day.</p><p><b>News in your orbit.</b></p></div>
<div><h4>Sections</h4>{''.join(f'<a href="{root}index.html#{i}">{n}</a>' for n,i in CATS[1:])}</div>
<div><h4>Follow Us</h4><a href="https://www.facebook.com/profile.php?id=61597510324295" target="_blank" rel="noopener">Facebook Page</a><a href="{root}index.html#latest">Latest News</a></div>
</div><div class="copy">© News Orbit Global — All rights reserved<br>
<span style="font-size:12px">👁 Readers (today / total):</span>
<img src="{counter}" alt="views" height="18" style="vertical-align:middle" loading="lazy"></div></footer>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
<script defer src="/_vercel/insights/script.js"></script>
{JS}</body></html>"""

def card(a, root=''):
    badge = '<span class="playbadge">▶</span>' if a.get('video') else ''
    return f"""<a class="card" data-search="{esc(a['headline']+' '+a['category'])}" href="{root}news/{a['slug']}.html">
<span class="thumb"><img src="{root}{a['image']}" alt="" loading="lazy">{badge}</span><div class="pad">
<span class="cat">{esc(a['category'])}</span><h3>{esc(a['headline'])}</h3>
<div class="meta">{esc(a['date'])}</div></div></a>"""

# ---------- homepage ----------
hero = arts[0]
side = ''.join(f"""<a class="sideitem" data-search="{esc(a['headline'])}" href="news/{a['slug']}.html">
<img src="{a['image']}" alt="" loading="lazy"><span><h4>{esc(a['headline'])}</h4>
<span class="meta">{esc(a['date'])}</span></span></a>""" for a in arts[1:6])

body = f"""<div class="leadgrid">
<a class="hero" data-search="{esc(hero['headline'])}" href="news/{hero['slug']}.html">
<img src="{hero['image']}" alt=""><div class="pad"><span class="cat">{esc(hero['category'])}</span>
<h2>{esc(hero['headline'])}</h2><p>{esc(hero.get('summary',''))}</p>
<div class="meta">{esc(hero['date'])}</div></div></a>
<aside class="side"><h3 class="sect">Latest News</h3>{side}</aside></div>
<div id="noresult">No news found. Try another search.</div>
<h2 class="sect" id="latest">Latest</h2>
<div class="grid">{''.join(card(a) for a in arts[1:13])}</div>"""

for name, sec in CATS[1:]:
    items = [a for a in arts if SECMAP.get(a['category']) == sec]
    inner = (f'<div class="grid">{"".join(card(a) for a in items[:8])}</div>' if items
             else '<div class="empty">News in this section is coming soon.</div>')
    body += f'<h2 class="sect" id="{sec}">{name}</h2>{inner}'

open(os.path.join(BASE, 'index.html'), 'w', encoding='utf-8').write(page('Latest News', body))

# ---------- article pages ----------
os.makedirs(os.path.join(BASE, 'news'), exist_ok=True)
for a in arts:
    paras = ''.join(f"<p>{esc(p)}</p>" for p in a['body'])
    rel = [x for x in arts if x['slug'] != a['slug'] and SECMAP.get(x['category']) == SECMAP.get(a['category'])]
    rel += [x for x in arts if x['slug'] != a['slug'] and x not in rel]
    relhtml = ''.join(card(x, root='../') for x in rel[:4])
    url = f"{SITE}/news/{a['slug']}"
    u = urllib.parse.quote(url, safe=''); t = urllib.parse.quote(a['headline'], safe='')
    share = f"""<div class="share">
<a class="sh-fb" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={u}">Share on Facebook</a>
<a class="sh-wa" target="_blank" rel="noopener" href="https://wa.me/?text={t}%20{u}">WhatsApp</a>
<a class="sh-x" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text={t}&url={u}">X</a>
<button class="sh-cp" onclick="copyLink(this)">🔗 Copy Link</button></div>"""
    media = (f'<video class="main" controls preload="metadata" poster="../{a["image"]}">'
             f'<source src="../{a["video"]}" type="video/mp4">Your browser does not support video.</video>'
             if a.get('video') else f'<img class="main" src="../{a["image"]}" alt="">')
    b = f"""<article><span class="cat">{esc(a['category'])}</span>
<h1>{esc(a['headline'])}</h1>
<div class="meta">News Orbit Global Desk | {esc(a['date'])}</div>{share}
{media}{paras}
<p><b>— News Orbit Global</b></p>{share}</article>
<h2 class="sect">Related News</h2><div class="grid">{relhtml}</div>"""
    open(os.path.join(BASE, 'news', a['slug'] + '.html'), 'w', encoding='utf-8').write(
        page(a['headline'], b, root='../', desc=a.get('summary'), ogimg=a['image'], url=url))
print(f"Built index + {len(arts)} articles (News Orbit Global)")
