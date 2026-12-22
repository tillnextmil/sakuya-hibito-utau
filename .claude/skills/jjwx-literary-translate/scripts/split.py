import re, json, sys, glob, os
from html import unescape
base = sys.argv[1]; out = sys.argv[2]
files = ['ch1-%d.xhtml'%i for i in range(1,14)]
blocks = []  # (kind, text/html)
for f in files:
    t = open(os.path.join(base,f), encoding='utf-8').read()
    body = t.split('<body',1)[1]
    # tokenise top-level-ish elements
    for m in re.finditer(r'<div class="title1">(.*?)</div>|<div class="epigraph">(.*?)</div>\s*(?=<p|<div)|<p class="subtitle">(.*?)</p>|<div class="image">\s*<img[^>]*src="([^"]+)"|<p class="(p1|v|text-author|cite)"[^>]*>(.*?)</p>|<p class="empty-line"/>', body, re.S):
        if m.group(1) is not None:
            blocks.append({'k':'title','t':unescape(re.sub('<[^>]+>','',m.group(1))).strip()})
        elif m.group(2) is not None:
            vs = [unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall(r'<p class="(?:v|text-author)">(.*?)</p>', m.group(2), re.S)]
            blocks.append({'k':'epigraph','t':vs})
        elif m.group(3) is not None:
            blocks.append({'k':'sub','t':unescape(re.sub('<[^>]+>','',m.group(3))).strip()})
        elif m.group(4) is not None:
            blocks.append({'k':'img','t':m.group(4)})
        elif m.group(5) is not None:
            h = m.group(6)
            if "<div class=\"image\">" in h:
                blocks.append({"k":"img","t":re.search(r"src=\"([^\"]+)\"",h).group(1)}); continue
            txt = re.sub(r'<a [^>]*>\[(\d+)\]</a>', r'[[n\1]]', h)
            em = '<em>' in txt
            txt = unescape(re.sub('<[^>]+>','',txt)).strip()
            if txt: blocks.append({'k':m.group(5),'t':txt,'em':em})
        else:
            blocks.append({'k':'br'})
json.dump(blocks, open(out,'w',encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(blocks))
