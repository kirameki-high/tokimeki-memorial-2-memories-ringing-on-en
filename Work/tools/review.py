"""review.py: write translations/review.html, Japanese and English side by side, from script_en.tsv."""
import html,os,re
H=os.path.dirname(os.path.abspath(__file__));D=os.path.join(H,'../../translations/')
NM={'SHK':"Hikari's route",'SKO':"Kotoko's route",'SSR':'Hikari and Kotoko route','SKS':"Kasumi's route",'SKD':"Kaedeko's route"}
EN={'SHK':'Hikari','SKO':'Kotoko','SSR':'Hikari and Kotoko','SKS':'Kasumi','SKD':'Kaedeko','SAK':'Akane','SHM':'Homura','SKR':'Kaori','SME':'Mei','SMY':'Miyuki','SMI':'Miho','SMA':'Maho','SMK':'Maeka','SFJ':'Shiori','STB':'Miharu','SSM':'Sumire','SBA':'Bad'}
def title(f):
    if f=='SSTART': return 'Opening: the cafe, a year after graduation'
    if f=='SKSYUEN': return "Kasumi's route: amusement park"
    if f=='SMISC02': return 'Shirayuki scenes'
    if f=='STEST': return 'Test scene left on the disc'
    if f.endswith('END'): return EN[f[:3]]+' ending'
    m=re.match(r'S..02(\d\d)(\d?)',f)
    if m: return f'{NM[f[:3]]}: February {int(m[1])}'+(f' (part {m[2]})' if m[2] else '')
    return EN[f[:3]]+' scenes'
T=[l.split('\t') for l in open(D+'script_en.tsv',encoding='utf8').read().split('\n')[1:] if l]
K={r[0][:-4] for r in T};key=lambda f:(f!='SSTART',['SHK','SKO','SSR','SKS','SKD'].index(f[:3]) if f[:3] in NM else 9,f.endswith('END'),f);S=[(f,title(f)) for f in sorted(K,key=key)]
o=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scenes so far: Japanese and English</title>
<style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;max-width:60rem;margin:0 auto;padding:1.5rem 1rem}h2{margin-top:2.5rem}.p{display:grid;grid-template-columns:1fr 1fr;gap:1rem;padding:.6rem 0;border-top:1px solid color-mix(in srgb,currentColor 18%,transparent)}.p div{overflow-wrap:anywhere}.c{background:color-mix(in srgb,currentColor 7%,transparent);padding:.6rem}.j{opacity:.75}@media(max-width:560px){.p{grid-template-columns:1fr;gap:.2rem}}</style>
<h1>Scenes so far</h1><p>Japanese and English side by side. "You" stands for the player's name, and "[nickname]" for the nickname the player picks. Branches follow one another, so after a choice you will see each answer in turn. Shaded rows are choices.</p>''']
o.append('<ul>'+''.join(f'<li><a href="#{k}">{t}</a></li>' for k,t in S)+'</ul>')
for k,t in S:
    o.append(f'<h2 id="{k}">{t}</h2>');pages=[]
    for r in (r for r in T if r[0]==k+'.BIN' and r[2]!='choice_last'):
        cont=pages and r[2]==pages[-1][-1][2] and (r[2]!='line' or r[3][:1]==' ')
        pages[-1].append(r) if cont else pages.append([r])
    for g in pages:
        x=lambda i:'<br>'.join(html.escape((p[i].replace('主人公','You') if i==3 else p[i]).replace('%e','[nickname]').strip(' \u3000')) for p in g)
        o.append(f'<div class="p{" c" if g[0][2]!="line" else ""}"><div class="j" lang="ja">{x(4)}</div><div>{x(3)}</div></div>')
open(D+'review.html','w',encoding='utf8').write('\n'.join(o))
