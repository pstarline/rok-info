"""Static site builder for rokadviser.kr (GitHub Pages, serves /docs).
Usage: python3 tools/build.py
Posts: src/posts/YYYY-MM-DD-slug.md with front matter:
---
title: ...
description: ... (검색 결과에 보일 120자 내외 요약)
tags: 태그1, 태그2
category: 휴가·외출 | 입대 준비 | 보직·병과 | 급여·혜택 | 생활 꿀팁 | 전역 준비
---
본문 (Markdown). 이미지는 static/img/<slug>/1.jpg … 로 두고 본문에 ![설명](1.jpg) 처럼 파일명만 쓴다.
"""
import os, re, json, html, shutil, datetime
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'site.json'), encoding='utf-8'))
SITE, URL = CFG['name'], CFG['url'].rstrip('/')
OUT = os.path.join(ROOT, 'docs')
esc = lambda s: html.escape(s, quote=True)

def load_posts():
    posts = []
    d = os.path.join(ROOT, 'src', 'posts')
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md'): continue
        raw = open(os.path.join(d, f), encoding='utf-8').read()
        m = re.match(r'---\n(.*?)\n---\n(.*)', raw, re.S)
        meta = dict(re.findall(r'^(\w+):\s*(.*)$', m.group(1), re.M))
        date, slug = f[:10], f[11:-3]
        body = m.group(2)
        body = re.sub(r'!\[([^\]]*)\]\(([^/)]+)\)', lambda x: f'![{x.group(1)}](/img/{slug}/{x.group(2)})', body)
        h = markdown.markdown(body, extensions=['tables', 'sane_lists'])
        h = h.replace('<img ', '<img loading="lazy" decoding="async" width="1080" height="1080" ')
        h = re.sub(r'<table>', '<div class="tbl"><table>', h).replace('</table>', '</table></div>')
        imgs = re.findall(r'/img/' + re.escape(slug) + r'/[^"\s)]+', h)
        text = re.sub(r'<[^>]+>', '', h)
        posts.append(dict(slug=slug, date=date, title=meta['title'], desc=meta.get('description', ''),
                          tags=[t.strip() for t in meta.get('tags', '').split(',') if t.strip()],
                          cat=meta.get('category', '군생활 정보'), html=h,
                          cover=imgs[0] if imgs else '', mins=max(1, round(len(re.sub(r'\s', '', text)) / 500))))
    return sorted(posts, key=lambda p: p['date'], reverse=True)

CSS = '''
/* ROKADVISER: 운행일지(driving log) concept. One bold element: the yellow road centre-line that runs through the post log. */
:root{--paper:#eef0ea;--paper2:#e3e7dd;--ink:#1e241c;--olive:#4a5a36;--olive-ink:#ffffff;--road:#f2c230;--mute:#5f685a;--line:#cdd3c6;
--d:"Do Hyeon","Apple SD Gothic Neo",sans-serif;--f:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif}
@media (prefers-color-scheme:dark){:root{--paper:#151913;--paper2:#1d2219;--ink:#e6eae0;--olive:#9db07e;--olive-ink:#151913;--road:#f2c230;--mute:#9aa392;--line:#2f362a;color-scheme:dark}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 17px/1.8 var(--f);word-break:keep-all;overflow-wrap:anywhere}
a{color:inherit}
img{max-width:100%;height:auto}
:focus-visible{outline:3px solid var(--road);outline-offset:3px}
.wrap{max-width:820px;margin:0 auto;padding-left:max(18px,env(safe-area-inset-left));padding-right:max(18px,env(safe-area-inset-right))}
/* header */
header.top{border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-block:16px}
.logo{text-decoration:none;font:400 26px/1 var(--d);letter-spacing:.02em}
nav{display:flex;gap:20px;white-space:nowrap}
nav a{text-decoration:none;font-size:15px;font-weight:500;color:var(--mute)}
nav a:hover{color:var(--ink)}
/* hero */
.hero{padding-block:56px 40px}
.hero h1{font:400 clamp(38px,8.4vw,74px)/1.1 var(--d);margin:0 0 22px;letter-spacing:-.01em}
.hero p{margin:0;max-width:34em;color:var(--mute);font-size:18px}
.hero .who{margin-top:18px;font-size:15px;color:var(--ink)}
.hero .who b{font-weight:600}
/* log */
.log-h{display:flex;align-items:baseline;justify-content:space-between;border-top:2px solid var(--ink);padding-top:14px;margin-top:8px}
.log-h h2{font:400 28px/1.2 var(--d);margin:0}
.log-h span{color:var(--mute);font-size:15px}
.log{list-style:none;margin:8px 0 64px;padding:0;position:relative}
.log::before{content:"";position:absolute;top:0;bottom:0;left:92px;width:4px;background:repeating-linear-gradient(to bottom,var(--road) 0 18px,transparent 18px 32px)}
.log li{position:relative;display:grid;grid-template-columns:72px 40px 1fr;align-items:start;padding-block:22px}
.log li+li{border-top:1px solid var(--line)}
.log time{font:400 26px/1 var(--d);text-align:right;padding-top:4px}
.log time small{display:block;font:500 12px/1.4 var(--f);color:var(--mute);margin-top:6px}
.log .dot{width:14px;height:14px;border-radius:50%;background:var(--paper);border:3px solid var(--olive);margin:8px 0 0 15px;position:relative;z-index:1}
.entry{display:grid;grid-template-columns:1fr 104px;gap:18px;text-decoration:none;min-width:0}
.entry .cat{font-size:14px;font-weight:600;color:var(--olive)}
.entry h3{font-size:20px;line-height:1.45;font-weight:700;margin:2px 0 6px;text-wrap:balance}
.entry:hover h3{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px;text-decoration-color:var(--road)}
.entry p{margin:0;font-size:15px;color:var(--mute);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.entry img{width:104px;height:104px;object-fit:cover;border-radius:6px;display:block}
/* article */
article{padding-block:40px 64px}
.post-head{max-width:68ch}
.post-meta{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:15px;color:var(--mute)}
.post-meta .cat{color:var(--olive);font-weight:600}
article h1{font:400 clamp(30px,6vw,46px)/1.25 var(--d);margin:14px 0 22px;text-wrap:balance}
.lane{height:4px;margin:0 0 30px;background:repeating-linear-gradient(to right,var(--road) 0 26px,transparent 26px 42px);max-width:68ch}
.body{max-width:68ch}
.body h2{font:400 28px/1.35 var(--d);color:var(--olive);margin:52px 0 14px;text-wrap:balance}
.body h3{font-size:19px;font-weight:700;margin:30px 0 8px}
.body p{margin:0 0 18px}
.body ul,.body ol{padding-left:22px;margin:0 0 20px}
.body li{margin-bottom:6px}
.body li::marker{color:var(--olive)}
.body strong{font-weight:700;background:linear-gradient(transparent 62%,color-mix(in srgb,var(--road) 45%,transparent) 62%)}
.body img{display:block;border-radius:8px;margin:6px 0 24px;width:100%}
.body blockquote{margin:22px 0;padding:4px 0 4px 18px;border-left:3px solid var(--olive);color:var(--mute)}
.body a{text-decoration-color:var(--olive);text-underline-offset:3px}
.tbl{overflow-x:auto;margin:0 0 24px}
table{border-collapse:collapse;width:100%;font-size:15px;min-width:420px}
th,td{padding:10px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{background:var(--olive);color:var(--olive-ink);font-weight:600}
tbody tr:nth-child(even) td{background:var(--paper2)}
.tags{display:flex;gap:6px 14px;flex-wrap:wrap;margin-top:36px;font-size:14px;color:var(--mute);max-width:68ch}
.ad{margin:28px 0}
.nb{white-space:nowrap}
article h1 .sub,.entry h3 .sub{display:block;font-family:var(--f);font-weight:500;color:var(--mute);letter-spacing:0}
article h1 .sub{font-size:clamp(17px,2.6vw,20px);line-height:1.5;margin-top:10px}
.entry h3 .sub{font-size:15px;line-height:1.5;margin-top:2px}
/* footer */
footer{border-top:1px solid var(--line);color:var(--mute);font-size:14px}
footer .wrap{padding-block:26px 44px;display:grid;gap:6px}
footer b{font:400 20px/1 var(--d);color:var(--ink);font-weight:400}
@media (max-width:600px){
 .hero{padding-block:40px 28px}
 .log::before{left:62px}
 .log li{grid-template-columns:48px 36px 1fr}
 .log time{font-size:20px}
 .log .dot{margin-left:13px}
 .entry{grid-template-columns:1fr 72px;gap:12px}
 .entry img{width:72px;height:72px}
 .entry h3{font-size:18px}
}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
'''

def page(title, desc, path, body, og_img='', jsonld=None, typ='website'):
    canon = URL + path
    ads = ''
    if CFG.get('adsense_client'):
        ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(CFG["adsense_client"])}" crossorigin="anonymous"></script>'
    verify = ''.join(f'<meta name="{esc(k)}" content="{esc(v)}">' for k, v in CFG.get('verify', {}).items())
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    og = f'<meta property="og:image" content="{URL}{og_img}">' if og_img else ''
    full_title = title if title == SITE else f'{title} | {SITE}'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(full_title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}"><link rel="alternate" type="application/rss+xml" title="{esc(SITE)}" href="{URL}/feed.xml">
<meta property="og:type" content="{typ}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:site_name" content="{esc(SITE)}"><meta property="og:locale" content="ko_KR">{og}
<meta name="twitter:card" content="summary_large_image">{verify}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Do+Hyeon&family=IBM+Plex+Sans+KR:wght@400;500;600;700&display=swap">
<style>{CSS}</style>{ads}{ld}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="/" aria-label="{esc(SITE)} 처음으로">{esc(CFG["logo"])}</a>
<nav><a href="/">전체 글</a><a href="/about/">소개</a></nav></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap"><b>{esc(CFG["logo"])}</b><span>현역 운전병이 공식 자료로 확인하고 쓰는 군생활 정보. 제도와 기준은 부대와 시기에 따라 다를 수 있으니 소속 부대에 꼭 확인하세요.</span><span>© {datetime.date.today().year} {esc(SITE)}</span></div></footer>
</body></html>'''

def split_title(title):
    main, _, sub = title.partition(' | ')
    return esc(main.strip()), esc(sub.strip())

def write(path, s):
    p = os.path.join(OUT, path.lstrip('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s)

def build():
    posts = load_posts()
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    if os.path.isdir(os.path.join(ROOT, 'static')):
        shutil.copytree(os.path.join(ROOT, 'static'), OUT, dirs_exist_ok=True)
    open(os.path.join(OUT, 'CNAME'), 'w').write(CFG['url'].split('//')[1].strip('/') + '\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    ad_slot = ''
    if CFG.get('adsense_client') and CFG.get('adsense_slot'):
        ad_slot = f'<div class="ad"><ins class="adsbygoogle" style="display:block" data-ad-client="{esc(CFG["adsense_client"])}" data-ad-slot="{esc(CFG["adsense_slot"])}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></div>'
    for p in posts:
        path = f'/posts/{p["slug"]}/'
        body = p['html']
        # 광고: 두 번째 소제목 앞에 1개
        if ad_slot:
            hs = [m.start() for m in re.finditer(r'<h2>', body)]
            if len(hs) >= 2: body = body[:hs[1]] + ad_slot + body[hs[1]:]
        art = f'''<article><header class="post-head"><div class="post-meta"><span class="cat">{esc(p["cat"])}</span><time datetime="{p["date"]}">{p["date"].replace("-", ".")}</time><span>{p["mins"]}분 읽기</span></div>
<h1>{split_title(p["title"])[0]}{f'<span class="sub">{split_title(p["title"])[1]}</span>' if split_title(p["title"])[1] else ''}</h1></header><div class="lane" aria-hidden="true"></div><div class="body">{body}</div>
<div class="tags">{"".join(f"<span>#{esc(t)}</span>" for t in p["tags"])}</div></article>'''
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p['desc'],
              "datePublished": p['date'], "dateModified": p['date'], "inLanguage": "ko-KR",
              "author": {"@type": "Person", "name": CFG['author']}, "mainEntityOfPage": URL + path,
              **({"image": URL + p['cover']} if p['cover'] else {})}
        write(path + 'index.html', page(p['title'], p['desc'], path, art, p['cover'], ld, 'article'))
    def entry(p):
        y, md = p["date"][:4], p["date"][5:].replace("-", ".")
        img = f'<img src="{p["cover"]}" alt="" loading="lazy" width="104" height="104">' if p["cover"] else ''
        return (f'<li><time datetime="{p["date"]}">{md}<small>{y}</small></time><span class="dot" aria-hidden="true"></span>'
                f'<a class="entry" href="/posts/{p["slug"]}/"><div><span class="cat">{esc(p["cat"])}</span><h3>{split_title(p["title"])[0]}{f'<span class="sub">{split_title(p["title"])[1]}</span>' if split_title(p["title"])[1] else ''}</h3><p>{esc(p["desc"])}</p></div>{img}</a></li>')
    log = ''.join(entry(p) for p in posts)
    hero = (f'<section class="hero"><h1>입대 전에 <span class="nb">궁금한 것,</span><br>여기서 한 번에</h1><p>입대 준비부터 보직, 월급과 혜택, 전역 준비까지. 군대에 대해 많이 묻는 것들을 하나씩 정리합니다.</p>'
            f'<p class="who"><b>2025년 7월 입대한 현역 운전병</b>이 쓰고, 제도와 숫자는 공식 자료로 확인한 것만 적습니다. <a href="/about/">운영자 소개</a></p></section>')
    log_html = f'<section aria-labelledby="log-h"><div class="log-h"><h2 id="log-h">운행일지</h2><span>글 {len(posts)}편</span></div><ol class="log" reversed>{log}</ol></section>'
    write('/index.html', page(SITE, CFG['description'], '/', hero + log_html))
    about = open(os.path.join(ROOT, 'src', 'about.md'), encoding='utf-8').read()
    write('/about/index.html', page('소개', CFG['description'], '/about/', f'<article><header class="post-head"><h1>소개</h1></header><div class="lane" aria-hidden="true"></div><div class="body">{markdown.markdown(about)}</div></article>'))
    write('/404.html', page('페이지를 찾을 수 없어요', CFG['description'], '/404.html', '<article><header class="post-head"><h1>페이지를 찾을 수 없어요</h1></header><div class="lane" aria-hidden="true"></div><div class="body"><p>주소가 바뀌었거나 삭제된 글이에요. <a href="/">운행일지에서 다른 글 보기</a></p></div></article>'))
    urls = [('/', posts[0]['date'] if posts else ''), ('/about/', '')] + [(f'/posts/{p["slug"]}/', p['date']) for p in posts]
    write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
          ''.join(f'<url><loc>{URL}{u}</loc>{f"<lastmod>{d}</lastmod>" if d else ""}</url>' for u, d in urls) + '</urlset>\n')
    write('/robots.txt', f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
    items = ''.join(f'<item><title>{esc(p["title"])}</title><link>{URL}/posts/{p["slug"]}/</link><guid>{URL}/posts/{p["slug"]}/</guid><pubDate>{datetime.datetime.strptime(p["date"], "%Y-%m-%d").strftime("%a, %d %b %Y 09:00:00 +0900")}</pubDate><description>{esc(p["desc"])}</description></item>' for p in posts[:30])
    write('/feed.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{esc(SITE)}</title><link>{URL}/</link><description>{esc(CFG["description"])}</description><language>ko</language>{items}</channel></rss>\n')
    if CFG.get('adsense_pub'):
        write('/ads.txt', f'google.com, {CFG["adsense_pub"]}, DIRECT, f08c47fec0942fa0\n')
    print(f'built {len(posts)} posts -> docs/')

if __name__ == '__main__':
    build()
