"""Production discovery metadata, without changing portable navigation links."""
import json
import hashlib
import re
import posixpath
import html
from urllib.parse import urljoin
from xml.sax.saxutils import escape


def enhance(directory, root):
    config = json.loads((root / 'source/production.json').read_text(encoding='utf-8'))
    base = config['canonicalBase'].rstrip('/') + '/'
    urls = []
    content = json.loads((root / 'source/content.json').read_text(encoding='utf-8-sig'))
    news = {x['id']:x for x in content['events'] if x.get('newsArticle')}
    css = '\n'.join((root / 'static' / name).read_text(encoding='utf-8-sig') for name in ('site.css', 'theme.css', 'light.css'))
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css).strip()
    (directory / 'portal.css').write_text(css, encoding='utf-8')
    images = json.loads((root / 'source/images.json').read_text(encoding='utf-8'))
    version = hashlib.sha256(css.encode()).hexdigest()[:12]
    js_version = hashlib.sha256((directory / 'site.js').read_text(encoding='utf-8').encode('utf-8')).hexdigest()[:12]
    error_page = directory / '404.html'
    if error_page.exists():
        error_page.write_text(re.sub(r'<link rel="stylesheet" href="[^"]+">', '', error_page.read_text(encoding='utf-8')).replace('</head>', '<style>'+css+'</style></head>'), encoding='utf-8')
    for page in sorted(directory.rglob('index.html')):
        relative = page.relative_to(directory).as_posix()
        canonical = base + relative
        text = page.read_text(encoding='utf-8')
        styles = r'<link rel="stylesheet" href="[^"]+">'
        # Inline the modest homepage stylesheet to avoid render-blocking requests.
        # Internal pages share one cached bundle with the same cascade.
        replacement = '<style>' + css + '</style>' if relative in ('pt/index.html', 'en/index.html') else '<link rel="stylesheet" href="' + posixpath.relpath('portal.css', posixpath.dirname(relative) or '.') + '">'
        replacement = replacement.replace('portal.css"', f'portal.css?v={version}"')
        text = text.replace('site.js"', f'site.js?v={js_version}"')
        if 'class="cct-gallery"' in text:
            # Keep the full frame visible even if a phone still holds the pre-gallery CSS.
            replacement += """<style>
@media(max-width:925px){
 .cct-media .cct-gallery{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
 .cct-media .cct-film{width:100%;min-width:0;max-width:480px;margin-inline:auto}
 .cct-film video{display:block;width:100%;max-width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#091d2c}
 .cct-film .cct-caption{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px 16px;margin-top:4px}
 .cct-caption a{display:inline-flex;align-items:center;min-height:44px}
 .cct-film h3{margin:0 0 4px}
}
@media(max-width:925px) and (orientation:landscape) and (max-height:440px){
 .cct-media .cct-film{max-width:min(480px,125svh)}
}
</style>"""
        first = re.search(styles, text)
        if first:
            text = text[:first.start()] + replacement + re.sub(styles, '', text[first.end():])
        def picture(match):
            tag = match[0]
            source = re.search(r'src="([^"]+)"', tag)
            if not source:
                return tag
            name = source[1].split('/')[-1]
            if name not in images:
                return tag
            prefix = source[1].rsplit('/', 1)[0] + '/'
            variants = ', '.join(prefix + v['file'] + ' ' + str(v['width']) + 'w' for v in images[name])
            return '<picture><source type="image/webp" srcset="' + variants + '" sizes="(max-width: 700px) 90vw, 600px">' + tag + '</picture>'
        text = re.sub(r'<img\b[^>]*>', picture, text)
        text = text.replace('</head>', f'<link rel="canonical" href="{canonical}"></head>')
        for item_id, item in news.items():
            if '/' + item_id + '/' not in '/' + relative:
                continue
            lang = 'pt' if relative.startswith('pt/') else 'en'
            title = html.escape(item['title'][lang], quote=True)
            description = html.escape(item['summary'][lang], quote=True)
            meta = f'<meta property="og:type" content="article"><meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="IBDCyber"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{description}">'
            schema = {'@context':'https://schema.org','@type':'NewsArticle','headline':item['title'][lang],'description':item['summary'][lang],'inLanguage':'pt-BR' if lang=='pt' else 'en','datePublished':item['publishedAt'],'dateModified':item['reviewedAt'],'mainEntityOfPage':canonical,'author':{'@type':'Organization','name':'IBDCyber'},'publisher':{'@type':'Organization','name':'Instituto Brasileiro de Defesa Cibernética'},'citation':[item['sourceUrl']]+[s['url'] for s in item.get('relatedSources',[])]}
            if item.get('media'):
                media = item['media']
                cover = base + media['cover']
                alt = html.escape(media['coverAlt'][lang], quote=True)
                meta = meta.replace('content="summary"', 'content="summary_large_image"')
                meta += f'<meta property="og:image" content="{cover}"><meta property="og:image:alt" content="{alt}"><meta name="twitter:image" content="{cover}"><meta name="twitter:image:alt" content="{alt}">'
                schema['image'] = cover
                schema['video'] = [{'@type':'VideoObject','name':clip['title'][lang],'description':clip.get('description',item['summary'])[lang],
                    'thumbnailUrl':base + clip.get(lang,clip)['poster'],'contentUrl':base + clip.get(lang,clip)['video'],'duration':clip['duration'],
                    'inLanguage':'pt-BR','subtitleLanguage':lang,'uploadDate':clip.get(lang,clip)['uploadedAt']} for clip in [*item['edits'],media]]
            text = text.replace('</head>', meta+'<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('</','<\\/')+'</script></head>')
        text = re.sub(r'(<link rel="alternate" hreflang="[^"]+" href=")([^"]+)',
                      lambda m: m[1] + urljoin(canonical, m[2]), text)
        if relative.startswith(('pt/', 'en/')):
            language = 'pt-BR' if relative.startswith('pt/') else 'en'
            text = text.replace('</head>', f'<link rel="alternate" hreflang="{language}" href="{canonical}"></head>')
        page.write_text(text, encoding='utf-8')
        urls.append(canonical)
    (directory / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{escape(url)}</loc></url>' for url in urls) + '</urlset>\n', encoding='utf-8')
    (directory / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: ' + base + 'sitemap.xml\n', encoding='utf-8')
