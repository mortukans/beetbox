#!/usr/bin/env python3
"""Validates every store text, then writes metadata/<locale>.md and the fastlane folders. Exit code 1 on any violation."""
import os,re,sys,unicodedata
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from metadata_source import M,PRIV
LIM=dict(name=30,subtitle=30,promo=170,keywords=100,desc=4000,new=4000)
RIVALS='incredibox sprunki groovepad garageband launchpad beatbox bandlab medly loopy blob opera'.split()
bad=[]
print(f'{"locale":7}{"name/30":>9}{"subt/30":>9}{"promo/170":>11}{"keyw/100":>10}{"desc/4000":>11}{"new":>6}')
for l,m in M.items():
    n={k:len(unicodedata.normalize('NFC',v)) for k,v in m.items()}
    print(f'{l:7}{n["name"]:>9}{n["subtitle"]:>9}{n["promo"]:>11}{n["keywords"]:>10}{n["desc"]:>11}{n["new"]:>6}')
    for k,v in n.items():
        if v>LIM[k]: bad.append(f'{l} {k} {v}>{LIM[k]}')
    ks=m['keywords'].split(','); used={w.lower() for w in re.findall(r'\w+',m['name']+' '+m['subtitle'])}
    if ' ' in m['keywords']: bad.append(f'{l} keywords contain a space')
    if len(set(ks))!=len(ks): bad.append(f'{l} duplicate keyword')
    for w in ks:
        if w.lower() in used: bad.append(f'{l} keyword "{w}" already in name/subtitle')
        if w.lower() in RIVALS: bad.append(f'{l} competitor name "{w}"')
    if '!' in ''.join(m.values()): bad.append(f'{l} exclamation mark')
    if '—' in ''.join(m.values()): bad.append(f'{l} em dash')
    note='\n> Latvian is not in App Store Connect\'s language list as far as we know. This text is for the web page, press, ads and a custom product page. See aso_and_launch.md.\n' if l=='lv' else ''
    open(f'{H}/../metadata/{l}.md','w').write(f'# {l}\n{note}\n## Name ({n["name"]}/30)\n{m["name"]}\n\n## Subtitle ({n["subtitle"]}/30)\n{m["subtitle"]}\n\n## Promotional text ({n["promo"]}/170)\n{m["promo"]}\n\n## Keywords ({n["keywords"]}/100)\n{m["keywords"]}\n\n## Description ({n["desc"]}/4000)\n{m["desc"]}\n\n## What\'s new ({n["new"]})\n{m["new"]}\n')
    d=f'{H}/../fastlane/'+('metadata_not_in_app_store_connect' if l=='lv' else 'metadata')+f'/{l}'; os.makedirs(d,exist_ok=True)
    for f,v in dict(name=m['name'],subtitle=m['subtitle'],promotional_text=m['promo'],keywords=m['keywords'],description=m['desc'],release_notes=m['new'],privacy_url=PRIV,support_url=PRIV.replace('privacy','support'),marketing_url=PRIV.replace('privacy.html','')).items(): open(f'{d}/{f}.txt','w').write(v+'\n')
r=f'{H}/../fastlane/metadata'
for f,v in dict(primary_category='MUSIC',secondary_category='ENTERTAINMENT',copyright='2026 Martins Mortukans').items(): open(f'{r}/{f}.txt','w').write(v+'\n')
print('\n'.join('FAIL '+b for b in bad) or 'All limits and rules pass'); sys.exit(bool(bad))
