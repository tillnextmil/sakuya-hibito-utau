import json, re, os, sys, zipfile, uuid, shutil
from html import escape
W = sys.argv[1]; OPS = sys.argv[2]; OUT = sys.argv[3]
chs = json.load(open(os.path.join(W,'chapters_img.json'), encoding='utf-8'))
names = ['00','01','02','03','04','05a','05b','06','07','08','09','10']
NOTES = {
 1:'我想永远年轻（英语）。',
 2:'龙舌兰日出、蓝色泻湖、海滩性感、螺丝起子、血腥玛丽、马里布日落、僵尸。',
 3:'锈钉。',
 4:'字面意思是“美国在考虑疯牛策略”，指遏制疯牛病的行动方案。',
 5:'布兰妮·斯皮尔斯给马口交。',
 6:'《全球化及其不满》。',
 7:'美国有快感。',
 8:'同样的狗屎，换了一天！',
 9:'同样的狗屎，换了一夜！',
 10:'“笨蛋，问题是经济！”——比尔·克林顿的竞选口号。',
}
def load(name):
    d = {}
    for line in open(os.path.join(W,'out',name+'.txt'), encoding='utf-8'):
        if line.startswith('###'): break
        m = re.match(r'\[(\d+)\]\s?(.*)', line.rstrip('\n'))
        if m: d[int(m.group(1))] = m.group(2).strip()
    return d
def fix(t):
    t = escape(t, quote=False)
    return re.sub(r'\[\[n(\d+)\]\]', lambda m: '<a class="nref" epub:type="noteref" href="notes.xhtml#n%s" id="r%s"><sup>[%s]</sup></a>'%(m.group(1),m.group(1),m.group(1)), t)
titles = ['专家评论'] + ['第%s章'%c for c in '一二三四五六七八九十']
groups = [[0],[1],[2],[3],[4],[5,6],[7],[8],[9],[10],[11]]
missing = []; images = set(); pages = []
for gi, grp in enumerate(groups):
    body = ['<h2 class="ch">%s</h2>'%titles[gi]]
    for ci in grp:
        tr = load(names[ci]); bl = chs[ci]
        i = -1
        for x in bl:
            k = x['k']
            if k != 'img': i += 1
            if k == 'br': body.append('<p class="gap"> </p>'); continue
            if k == 'img':
                images.add(x['t']); body.append('<div class="img"><img src="%s" alt=""/></div>'%x['t']); continue
            t = tr.get(i)
            if not t: missing.append((names[ci], i)); t = '【缺译】'
            if k == 'title': continue
            if k == 'epigraph':
                lines = [s.strip() for s in t.split('/')]
                body.append('<div class="epi">' + ''.join('<p class="v">%s</p>'%fix(s) for s in lines) + '</div>')
            elif k == 'text-author': body.append('<p class="author">——%s</p>'%fix(t.lstrip('—— ')))
            elif k == 'sub': body.append('<p class="sub">%s</p>'%fix(t))
            elif k == 'v': body.append('<p class="v">%s</p>'%fix(t))
            elif k == 'cite': body.append('<blockquote><p>%s</p></blockquote>'%fix(t))
            else:
                cls = ' class="em"' if x.get('em') else ''
                body.append('<p%s>%s</p>'%(cls, fix(t)))
    pages.append(('c%02d.xhtml'%gi, titles[gi], '\n'.join(body)))
notes = '<h2 class="ch">注释</h2>\n' + '\n'.join('<aside epub:type="footnote" id="n%d"><p><a href="%s#r%d">[%d]</a> %s</p></aside>'%(n, next(p[0] for p in pages if 'id="r%d"'%n in p[2]), n, n, t) for n,t in NOTES.items())
pages.append(('notes.xhtml','注释',notes))
def xhtml(title, body):
    return '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="zh-CN" lang="zh-CN">\n<head><meta charset="utf-8"/><title>%s</title><link rel="stylesheet" href="style.css" type="text/css"/></head>\n<body>\n%s\n</body></html>'%(escape(title), body)
css = '''body{font-family:serif;line-height:1.8;margin:0 1em;}
p{text-indent:2em;margin:0 0 .6em 0;text-align:justify;}
p.em{font-style:italic;}
h2.ch{text-align:center;margin:2em 0 1.5em;font-weight:bold;}
p.sub{text-align:center;text-indent:0;margin:1em 0;font-weight:bold;}
div.epi{margin:1em 2em 0 4em;font-size:.95em;}
p.v{text-indent:0;margin:0;}
p.author{text-align:right;text-indent:0;margin:.3em 2em 1.2em 0;font-size:.9em;}
p.gap{margin:.4em 0;}
div.img{text-align:center;margin:1em 0;} div.img img{max-width:100%;}
blockquote{margin:.5em 2em;}
a.nref{text-decoration:none;} aside p{text-indent:0;}
h1.t{text-align:center;margin-top:30%;} p.c{text-align:center;text-indent:0;}'''
bid = 'urn:uuid:' + str(uuid.uuid5(uuid.NAMESPACE_URL, 'pelevin-jjwx-1-10'))
title = '狼人圣书（前十章 · 晋江风译本）'
titlepage = '<h1 class="t">狼人圣书</h1><p class="c">维克多·佩列文 著</p><p class="c">前十章 · 晋江风中译试读</p>'
pages.insert(0, ('title.xhtml', '扉页', titlepage))
nav = '<nav epub:type="toc" id="toc"><h2>目录</h2><ol>' + ''.join('<li><a href="%s">%s</a></li>'%(f,t) for f,t,_ in pages) + '</ol></nav>'
ncx = '<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="%s"/></head><docTitle><text>%s</text></docTitle><navMap>'%(bid,title) + ''.join('<navPoint id="p%d" playOrder="%d"><navLabel><text>%s</text></navLabel><content src="%s"/></navPoint>'%(i,i+1,t,f) for i,(f,t,_) in enumerate(pages)) + '</navMap></ncx>'
items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>','<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>','<item id="css" href="style.css" media-type="text/css"/>','<item id="cover" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>','<item id="coverpage" href="cover.xhtml" media-type="application/xhtml+xml"/>']
for j,img in enumerate(sorted(images)): items.append('<item id="img%d" href="%s" media-type="image/jpeg"/>'%(j,img))
for j,(f,t,_) in enumerate(pages): items.append('<item id="x%d" href="%s" media-type="application/xhtml+xml"/>'%(j,f))
spine = '<itemref idref="coverpage"/>' + ''.join('<itemref idref="x%d"/>'%j for j in range(len(pages)))
opf = '''<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bid" xml:lang="zh-CN"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bid">%s</dc:identifier><dc:title>%s</dc:title><dc:creator>维克多·佩列文</dc:creator><dc:language>zh-CN</dc:language><meta property="dcterms:modified">2026-12-21T00:00:00Z</meta><meta name="cover" content="cover"/></metadata><manifest>%s</manifest><spine toc="ncx">%s</spine></package>'''%(bid,title,''.join(items),spine)
with zipfile.ZipFile(OUT,'w') as z:
    z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
    z.writestr('META-INF/container.xml','<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>', compress_type=zipfile.ZIP_DEFLATED)
    w = lambda n,s: z.writestr('OEBPS/'+n, s, compress_type=zipfile.ZIP_DEFLATED)
    w('content.opf',opf); w('toc.ncx',ncx); w('style.css',css); w('nav.xhtml',xhtml('目录',nav))
    w('cover.xhtml',xhtml('封面','<div class="img"><img src="images/cover.jpg" alt="封面"/></div>'))
    for f,t,b in pages: w(f, xhtml(t,b))
    for img in images|{'images/cover.jpg'}: z.write(os.path.join(OPS,img),'OEBPS/'+img, compress_type=zipfile.ZIP_DEFLATED)
print('missing', len(missing), missing[:20]); print('written', OUT)
