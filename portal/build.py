import json,html,re,shutil
from portable import make_portable
from redesign import render_home, hearing_media, hearing_links
from journeys import pathways, timeline, agenda_groups
from pathlib import Path
ROOT=Path(__file__).resolve().parent; DIST=ROOT/'dist'
DIST.mkdir(parents=True, exist_ok=True)
shutil.copytree(ROOT/'static', DIST, dirs_exist_ok=True)
data=json.loads((ROOT/'source/content.json').read_text(encoding='utf-8-sig'))
pages={p['id']:p for p in data['pages']}
def esc(v):return html.escape(str(v),quote=True)
def tx(lang,pt,en):return pt if lang=='pt' else en
def href(id,lang):
 if id=='home':return '/'+lang+'/'
 if id=='search':return '/'+lang+'/'+tx(lang,'busca','search')+'/'
 if id=='sitemap':return '/'+lang+'/'+tx(lang,'mapa-do-site','sitemap')+'/'
 return '/'+lang+'/'+pages[id]['slug'][lang].strip('/')+'/'
def detail(kind,item,lang):return href('knowledge' if kind=='knowledge' else 'agenda',lang)+item['id']+'/'
def link(id,lang,label=None,cls='text-link'):return f'<a class="{cls}" href="{href(id,lang)}">{esc(label or pages[id][lang]["title"])} <span aria-hidden="true">↗</span></a>'
def button(id,lang,label,secondary=False):return f'<a class="button {"secondary" if secondary else ""}" href="{href(id,lang)}">{esc(label)}<span class="arrow" aria-hidden="true">↗</span></a>'
def header(id,lang,alternate=None):
 other='en' if lang=='pt' else 'pt'
 labels={'pt':['O Instituto','Atuação e serviços','Conhecimento','FPCIBERSEG','Agenda','Cooperação','Contato'],'en':['The Institute','Our work','Knowledge','FPCIBERSEG','Events','Cooperation','Contact']}
 ids=['institute','work','knowledge','front','agenda','cooperation','contact']
 nav=''.join(f'<a href="{href(k,lang)}" {"aria-current=page" if k==id else ""}>{label}</a>' for k,label in zip(ids,labels[lang]))
 return f'''<a class="skip" href="#main">{tx(lang,'Ir para o conteúdo','Skip to content')}</a><header class="site-header"><div class="wrap"><div class="utility"><span>{tx(lang,'Instituição técnica, apartidária e sem fins lucrativos','Technical, nonpartisan and nonprofit institution')}</span><div class="lang"><span class="location">Brasília, Brasil</span><a href="{href(id,lang) if id in pages or id in ['search','sitemap'] else '#'}" aria-current="page" lang="{lang}">{lang.upper()}</a><a href="{alternate or href(id,other)}" lang="{other}" aria-label="{tx(lang,'EN: Read this page in English','PT: Ler esta página em português')}">{other.upper()}</a></div></div><div class="header-main"><div class="brand-row"><a class="brand" href="{href('home',lang)}" aria-label="IBDCyber {tx(lang,'início','home')}"><img src="/assets/logo-white.svg" width="128" height="84" alt="IBDCyber"><span>Instituto Brasileiro<br>de Defesa Cibernética</span></a><div class="header-actions"><a class="search-link" href="{href('search',lang)}"><span class="search-icon" aria-hidden="true"></span>{tx(lang,'Buscar','Search')}</a><button type="button" class="menu-toggle" aria-controls="navigation" aria-expanded="false">Menu</button></div></div><nav class="nav" id="navigation" aria-label="{tx(lang,'Navegação principal','Main navigation')}">{nav}</nav></div></div></header>'''
def footer(lang,show_contact=True):
 html=f'''<section class="cta-band"><div class="wrap"><div><h2>{tx(lang,'O diálogo começa com uma questão concreta.','A useful conversation starts with a specific question.')}</h2><p>{tx(lang,'Conheça os caminhos para apresentar uma pauta de pesquisa, formação ou cooperação institucional.','Explore ways to discuss a research topic, an education need or institutional cooperation.')}</p></div>{button('contact',lang,tx(lang,'Fale com o Instituto','Contact the Institute'))}</div></section><footer class="site-footer"><div class="wrap"><div class="footer-top"><div><img class="footer-brand" src="/assets/logo-white.svg" width="150" height="99" alt="IBDCyber" loading="lazy"><p>Instituto Brasileiro de Defesa Cibernética<br>{tx(lang,'Estudos, formação e diálogo sobre políticas públicas de cibersegurança.','Research, education and dialogue on cybersecurity policy.')}</p></div><div><h2>{tx(lang,'Institucional','Institution')}</h2>{link('institute',lang)}{link('governance',lang)}{link('leadership',lang)}{link('front',lang)}</div><div><h2>{tx(lang,'Informações','Information')}</h2>{link('privacy',lang)}{link('accessibility',lang)}{link('sitemap',lang,tx(lang,'Mapa do site','Site map'))}<a href="https://www.instagram.com/institutociberbr/">Instagram ↗</a></div></div><div class="footer-bottom"><span>© 2026 IBDCyber · Brasília, Brasil</span><a href="mailto:administrativo@ibdcyber.org.br">administrativo@ibdcyber.org.br</a></div></div></footer>'''
 return html if show_contact else html.split('</section>',1)[1]
def section_html(s,index,lang):
 parts=[f'<section id="section-{index}"><h2>{esc(s["heading"])}</h2>']
 parts.extend(f'<p>{esc(p)}</p>' for p in s.get('paragraphs',[]))
 if s.get('items'):
  parts.append('<ul>'+''.join(f'<li>{esc(x)}</li>' for x in s['items'])+'</ul>')
 if s.get('records'):
  parts.append('<div class="work-records">')
  for ref in s['records']:
   item=next(x for x in data['events'] if x['id']==ref['event'])
   parts.append(f'<a href="{detail("events",item,lang)}"><time datetime="{item["date"]}">{item["date"][:4]}</time><span>{esc(ref["label"])}</span><span aria-hidden="true">→</span></a>')
  parts.append('</div>')
 if s.get('areas'):
  parts.append('<div class="work-topics">')
  for key,description in s['areas'].items():
   parts.append(f'<a href="{href(key,lang)}"><h3>{esc(pages[key][lang]["title"])} <span aria-hidden="true">→</span></h3><p>{esc(description)}</p></a>')
  parts.append('</div>')
 if s.get('proposals'):
  parts.append('<dl class="cooperation-options">')
  for title,description in s['proposals']:
   parts.append(f'<div><dt>{esc(title)}</dt><dd>{esc(description)}</dd></div>')
  parts.append('</dl>')
 if s.get('sample'):
  label,message=s['sample']
  parts.append(f'<div class="proposal-example"><strong>{esc(label)}</strong><p>{esc(message)}</p></div>')
 if s.get('contact'):
  email=esc(pages['contact']['email'])
  parts.append(f'<a class="work-email" href="mailto:{email}">{email}</a>')
 return ''.join(parts)+'</section>'
def resource(item,lang):
 return f'<article class="resource" data-filter-item data-category="{esc(item["topic"][lang])}"><p class="tag">{esc(item["kind"][lang])} · {esc(item["topic"][lang])}</p><h3><a href="{detail("knowledge",item,lang)}">{esc(item["title"][lang])}</a></h3><p>{esc(item["summary"][lang])}</p><dl class="resource-meta"><dt>{tx(lang,"Autoria","Publisher")}</dt><dd>{esc(item["sourceLabel"])}</dd><dt>{tx(lang,"Idioma da fonte","Source language")}</dt><dd>{esc(item.get("sourceLanguage",{}).get(lang,""))}</dd><dt>{tx(lang,"Consulta","Reviewed")}</dt><dd>{esc(item["date"])}</dd></dl><a class="text-link" href="{detail("knowledge",item,lang)}">{tx(lang,"Consultar referência","Explore resource")} ↗</a></article>'
def event(item,lang):
 return f'<a class="agenda-item" data-filter-item data-category="{esc(item["type"][lang])}" href="{detail("events",item,lang)}"><time datetime="{esc(item.get("startDate",item["date"]))}">{esc(item["displayDate"][lang])}</time><div><h3>{esc(item["title"][lang])}</h3><p>{esc(item["type"][lang])}</p></div><span aria-hidden="true">↗</span></a>'
def agenda_entry(item,lang):
 url=detail('events',item,lang)
 category=esc(item['type'][lang])
 summary=esc(item.get('listing',item['summary'])[lang])
 label=esc(item['displayDate'][lang]) if len(item['date'])>4 else ''
 date=f'<time datetime="{esc(item["date"])}">{label}</time>' if label else ''
 video=f'<a class="agenda-watch" href="{url}#videos">{tx(lang,"Assista aos vídeos","Watch the videos")} ↗</a>' if item.get('media') else ''
 return f'''<article class="agenda-entry" data-filter-item data-category="{category}">
 <div class="entry-meta">{date}<span>{category}</span></div>
 <div><h3><a href="{url}">{esc(item['title'][lang])}<span aria-hidden="true"> →</span></a></h3>
 <p>{summary}</p>{video}</div></article>'''

def filters(items,key,lang):
 agenda=key=='type'
 cats=sorted(set(x[key][lang] for x in items))
 return f'''<form class="filters" data-filters><label>{tx(lang,('Buscar na agenda' if agenda else 'Buscar nesta seção'),('Search events' if agenda else 'Search this section'))}<input type="search" name="q" placeholder="{tx(lang,('Ex.: Senado, RSA, 2025' if agenda else 'Palavra ou assunto'),('Try Senate, RSA or 2025' if agenda else 'Keyword or topic'))}"></label><label>{tx(lang,('Tipo de atividade' if agenda else 'Filtrar por tema'),('Event type' if agenda else 'Filter by topic'))}<select name="topic"><option value="">{tx(lang,('Todos os tipos' if agenda else 'Todos os temas'),('All types' if agenda else 'All topics'))}</option>{''.join('<option>'+esc(c)+'</option>' for c in cats)}</select></label><button class="button light" type="reset">{tx(lang,'Limpar','Reset')}</button></form><p class="filter-count" role="status" aria-live="polite"></p><p class="empty" hidden>{tx(lang,'Nenhum resultado nesta seleção. Limpe os filtros ou tente outro termo.','No results for this selection. Reset the filters or try another term.')}</p>'''
def heading(lang,title,eyebrow,intro,parent=None):
 return f'<section class="page-heading"><div class="wrap"><div class="breadcrumb"><a href="{href("home",lang)}">{tx(lang,"Início","Home")}</a> / '+(f'<a href="{href(parent,lang)}">{esc(pages[parent][lang]["title"])}</a> / ' if parent else '')+f'{esc(title)}</div><p class="eyebrow">{esc(eyebrow)}</p><h1>{esc(title)}</h1><p class="lead">{esc(intro)}</p></div></section>'
def standard(id,lang):
 p=pages[id][lang];sections=p['sections'];side=''.join(f'<a href="#section-{i}">{esc(s["heading"])}</a>' for i,s in enumerate(sections))
 extra=''
 if id in ['institute','governance','leadership']:extra='<div class="buttons">'+link('governance',lang)+link('leadership',lang)+'</div>'
 elif id=='contact':extra='<div class="buttons"><a class="button" href="https://www.instagram.com/institutociberbr/">Instagram @institutociberbr ↗</a></div>'
 elif id=='front':extra='<div class="source-box">'+tx(lang,'Registro oficial da Frente no Senado Federal','Official Senate record for the parliamentary front')+': <a href="https://www25.senado.leg.br/web/atividade/conselhos/-/conselho/FPCIBERSEG">FPCIBERSEG ↗</a><br>'+tx(lang,'Secretaria Executiva: registro de 25/03/2025','Executive Secretary: record of 25 March 2025')+': <a href="https://legis.senado.leg.br/atividade/comissoes/comissao/2716/reuniao/13380">'+tx(lang,'Consultar registro','View record')+' ↗</a></div>'
 if id in ['front','leadership']:
  extra+='<div class="source-box"><strong>'+tx(lang,'Designação pessoal documentada','Documented personal appointment')+'</strong><p>'+tx(lang,'O resultado da reunião de 25/03/2025 registra a designação de Carlos Diego de Araújo Pinto e Lima, diretor-presidente do IBDCyber, como Secretário Executivo da FPCIBERSEG. O registro comprova a função pessoal naquela data; não constitui instrumento de parceria entre o Instituto e a Frente.','The record of the meeting on 25 March 2025 names Carlos Diego de Araújo Pinto e Lima, president of IBDCyber, as Executive Secretary of FPCIBERSEG. It documents a personal appointment on that date; it is not a partnership agreement between the Institute and the Front.')+'</p><a href="https://legis.senado.gov.br/sdleg-getter/documento/download/b0c46488-a5c9-4af2-acc7-cc2272e97218">'+tx(lang,'Resultado oficial, página 2 (PDF)','Official meeting outcome, page 2 (PDF)')+'</a></div>'
 pic=''
 if id=='leadership':pic=f'<figure><img class="portrait" src="/assets/director.png" alt="{tx(lang,'Carlos Diego de Araújo, diretor-presidente do IBDCyber','Carlos Diego de Araújo, president of IBDCyber')}" width="880" height="1280"><figcaption>{tx(lang,"Acervo da apresentação institucional do IBDCyber.","From the IBDCyber institutional presentation.")}</figcaption></figure>'
 listing=''
 if id=='knowledge':listing=filters(data['knowledge'],'topic',lang)+'<div class="small-grid">'+''.join(resource(x,lang) for x in data['knowledge'])+'</div>'
 if id=='agenda':
  toggle='<button hidden type="button" class="agenda-toggle" aria-expanded="false" aria-controls="agenda-filters">'+tx(lang,'Buscar e filtrar','Search and filter')+'</button>'
  listing=toggle+filters(data['events'],'type',lang).replace('<form ','<form id="agenda-filters" ')+agenda_groups(data['events'],lang,agenda_entry)
  return '<main id="main" class="calendar-page">'+heading(lang,p['title'],p['eyebrow'],p['intro'])+'<div class="wrap event-calendar">'+listing+'</div></main>'
 if id=='front':listing=timeline(data['events'],lang,detail)
 if id=='knowledge':
  return '<main id="main">'+heading(lang,p['title'],p['eyebrow'],p['intro'])+'<section class="wrap section knowledge-library" aria-label="'+tx(lang,'Acervo de conhecimento','Knowledge collection')+'">'+listing+'</section></main>'
 contact_card=''
 if id=='contact':
  email=esc(pages[id]['email'])
  contact_card=f'<section class="wrap contact-primary" aria-labelledby="contact-email-heading"><div><h2 id="contact-email-heading">{tx(lang,"E-mail administrativo","Administrative email")}</h2><a class="contact-email" href="mailto:{email}">{email}<span aria-hidden="true"> ↗</span></a><p>{tx(lang,"Clique no endereço para escrever ao Instituto.","Select the address to email the Institute.")}</p></div></section>'
 return '<main id="main">'+heading(lang,p['title'],p['eyebrow'],p['intro'])+contact_card+f'<div class="wrap article-layout"><aside class="side-nav" aria-label="{tx(lang,"Nesta página","On this page")}"><h2>{tx(lang,"Nesta página","On this page")}</h2>{side}</aside><article class="body-content">{pic}{"".join(section_html(s,i,lang) for i,s in enumerate(sections))}{listing}{extra}</article></div></main>'
home=lambda lang:render_home(lang,pages,data,tx,link,button,event,resource).replace('<section class="section about-overview">', pathways(lang, href)+'<section class="section about-overview">')
index={'pt':[],'en':[]}
def save(path,title,description,body,id,lang,alternate=None):
 alt=alternate or href(id,'en' if lang=='pt' else 'pt')
 doc=f'''<!doctype html><html lang="{'pt-BR' if lang=='pt' else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | IBDCyber</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow"><meta name="theme-color" content="#06192b"><link rel="alternate" hreflang="{'en' if lang=='pt' else 'pt-BR'}" href="{alt}"><link rel="icon" href="/assets/logo-white.png"><link rel="stylesheet" href="/site.css"><link rel="stylesheet" href="/theme.css"><link rel="stylesheet" href="/light.css?v=contact-20261103"><script src="/site.js" defer></script></head><body>{header(id,lang,alt)}<noscript><p class="no-js">{tx(lang,'As páginas e os links funcionam sem JavaScript. Busca e filtros precisam dele para atualizar os resultados.','Pages and links work without JavaScript. Search and filters require it to update results.')}</p><style>.nav{{display:flex!important}}.menu-toggle{{display:none}}</style></noscript>{body}{footer(lang,id not in ('work','cooperation'))}</body></html>'''
 out=DIST/path.strip('/')/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(doc,encoding='utf-8')
 return doc
for lang in ['pt','en']:
 for id,p in pages.items():
  text=' '.join([p[lang]['intro']]+[str(s) for s in p[lang]['sections']]);index[lang].append({'title':p[lang]['title'],'description':p[lang]['description'],'text':text,'url':href(id,lang)})
  save(href(id,lang),p[lang]['title'],p[lang]['description'],home(lang) if id=='home' else standard(id,lang),id,lang)
 for kind in ['knowledge','events']:
  for item in data[kind]:
   parent='knowledge' if kind=='knowledge' else 'agenda';title=item['title'][lang];summary=item['summary'][lang]
   paras=item.get('body',{}).get(lang,[])
   if kind=='knowledge' and not paras: paras=[tx(lang,'Este material é uma referência externa selecionada para consulta. A autoria, a atualização e o conteúdo integral pertencem à instituição indicada na fonte.','This is a selected external resource. Authorship, updates and the complete content belong to the institution named as its source.')]
   label=item['topic'][lang] if kind=='knowledge' else item['type'][lang]
   if kind=='events': label+=' · '+item['displayDate'][lang]
   body='<main id="main">'+heading(lang,title,label,summary,parent)+'<div class="wrap article-layout"><aside class="side-nav">'+link(parent,lang,tx(lang,'Voltar à agenda','All events') if kind=='events' else tx(lang,'Voltar à listagem','Back to listing'))+'</aside><article class="body-content">'
   img='rsa' if 'rsa' in item['id'].lower() else 'mission' if 'miss' in item['id'].lower() else None
   if img:body+=f'<figure><img src="/assets/{img}.png" alt="{esc(title)}"><figcaption>{tx(lang,"Registro da apresentação institucional do IBDCyber.","Image from the IBDCyber institutional presentation.")}</figcaption></figure>'
   if item.get('media'):
    body+=hearing_links(item,lang)
    if item.get('photo'):
     photo=next(slide for slide in data['carousel']['slides'] if slide['image']==item['photo'])
     body+=f'''<figure class="hearing-photo"><img src="{esc(photo['image'])}" width="{photo['width']}" height="{photo['height']}" style="display:block;width:100%;height:auto;max-height:none;object-fit:contain" alt="{esc(photo['alt'][lang])}"><figcaption>{esc(photo['caption'][lang])}</figcaption></figure>'''
   body+=''.join('<p>'+esc(p)+'</p>' for p in paras if kind!='knowledge' or p.strip()!=summary.strip())
   for s in item.get('sections',[]):
    body+='<section><h2>'+esc(s['heading'][lang])+'</h2>'+''.join('<p>'+esc(v)+'</p>' for v in s['paragraphs'][lang])+'</section>'
   if item.get('agenda'): body+='<h2>'+tx(lang,'Pauta','Agenda')+'</h2><ul>'+''.join('<li>'+esc(topic)+'</li>' for topic in item['agenda'][lang])+'</ul>'
   if kind=='events' and item.get('sourceUrl'):
    source=tx(lang,'Apresentação do IBDCyber','IBDCyber presentation') if item['id'] in ('rsa2025','mission2024') else tx(lang,'Senado Federal','Brazilian Senate')
    body+='<div class="source-box"><a href="'+esc(item['sourceUrl'])+'">'+tx(lang,'Fonte','Source')+': '+source+' ↗</a></div>'
   elif item.get('sourceType')=='institutional-notice':
    body+='<div class="source-box"><strong>'+tx(lang,'Comunicado do IBDCyber','IBDCyber announcement')+'</strong><p>'+tx(lang,'Data do comunicado: ','Announcement date: ')+esc(item.get('sourceDate',item['date']))+'</p></div>'
   else:
    body+=f'<div class="source-box"><strong>{tx(lang,"Fonte","Source")}: {esc(item["sourceLabel"])}</strong><p><a href="{esc(item["sourceUrl"])}">{tx(lang,"Abrir documento ou página de origem","Open source document or page")} ↗</a></p><span>{tx(lang,"Referência conferida em: ","Source checked on: ")+esc(item.get("reviewedAt",item.get("date","2026-10-17")))}</span></div>'
   if item.get('relatedSources'):
    body+='<section><h2>'+tx(lang,'Documentos e cobertura','Documents and coverage')+'</h2><ul>'+''.join('<li><a href="'+esc(s.get('urlByLanguage',{}).get(lang,s['url']))+'">'+esc(s['label'][lang])+'</a></li>' for s in item['relatedSources'] if not item.get('media') or s['url'] not in (item['videoUrl'],item['clipUrl'],item['press']['url']))+'</ul></section>'
   if item.get('newsArticle'):
    body+='<div class="share-story"><button class="button light" type="button" data-share-story>'+tx(lang,'Compartilhar esta cobertura','Share this coverage')+'</button><p data-share-status role="status"></p></div>'
   body+='</article></div>'
   if item.get('media'): body+=hearing_media(item,lang)
   body+='</main>'
   save(detail(kind,item,lang),title,summary,body,parent,lang,detail(kind,item,'en' if lang=='pt' else 'pt'))
   index[lang].append({'title':title,'description':summary,'text':' '.join(paras+([item['media']['description'][lang]] if item.get('media') else [])+item.get('agenda',{}).get(lang,[])+[v for s in item.get('sections',[]) for v in s['paragraphs'][lang]]),'url':detail(kind,item,lang)})
 title=tx(lang,'Mapa do site','Site map');body='<main id="main">'+heading(lang,title,tx(lang,'Navegação','Navigation'),tx(lang,'Todas as páginas do portal em um só lugar.','All portal pages in one place.'))+'<section class="section"><div class="wrap"><ul class="sitemap-list">'+''.join('<li>'+link(id,lang)+'</li>' for id in pages)+'</ul></div></section></main>'
 save(href('sitemap',lang),title,title,body,'sitemap',lang)
 title=tx(lang,'Buscar no portal','Search the portal');payload=json.dumps(index[lang],ensure_ascii=False).replace('</','<\\/')
 body='<main id="main">'+heading(lang,title,tx(lang,'Encontre o que precisa','Find what you need'),tx(lang,'Pesquise páginas, atividades e referências por assunto.','Search pages, activities and resources by topic.'))+f'<section class="section"><div class="wrap"><form class="search-form" role="search"><label class="sr-only" for="site-search">{tx(lang,"Termo de busca","Search term")}</label><input id="site-search" type="search" name="q" required placeholder="{tx(lang,"Ex.: formação, Parlamento, cooperação","E.g. education, Parliament, cooperation")}"><button class="button" type="submit">{tx(lang,"Buscar","Search")}</button></form><p role="status" aria-live="polite" data-search-status>{tx(lang,"Digite um assunto, uma atividade ou o nome de uma página.","Enter a topic, activity or page name.")}</p><ul class="search-results"></ul><script type="application/json" id="search-index">{payload}</script></div></section></main>'
 save(href('search',lang),title,title,body,'search',lang)
(DIST/'index.html').write_text('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/pt/"><title>IBDCyber</title></head><body><a href="/pt/">Português</a> · <a href="/en/">English</a></body></html>',encoding='utf-8')
(DIST/'404.html').write_text('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Página não encontrada | IBDCyber</title><link rel="stylesheet" href="/site.css"><link rel="stylesheet" href="/theme.css"><link rel="stylesheet" href="/light.css?v=contact-20261103"></head><body><main class="wrap section"><p class="eyebrow">IBDCyber</p><h1>Página não encontrada</h1><p>O endereço pode ter mudado. / This page could not be found.</p><a class="button" href="/pt/">Início</a> <a class="button light" href="/en/">Home in English</a></main></body></html>',encoding='utf-8')
(DIST/'content.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(DIST/'robots.txt').write_text('User-agent: *\nAllow: /\n',encoding='utf-8')
manifest=ROOT/'.openai/hosting.json';m=json.loads(manifest.read_text(encoding='utf-8-sig'));m['static']={'directory':'dist'};manifest.write_text(json.dumps(m,indent=2),encoding='utf-8')
make_portable(DIST)
from production import enhance
enhance(DIST, ROOT)
print('Built',len(list(DIST.rglob('index.html'))),'portable HTML routes')
