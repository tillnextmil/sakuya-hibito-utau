"""用法: build_full.py WORK OPS OUT.epub —— 把 WORK/out/*.txt 译文按 blocks2.json 的结构填回整本 EPUB。"""
import json, re, os, sys, zipfile, uuid
from html import escape
W, OPS, OUT = sys.argv[1:4]
J = lambda n: json.load(open(os.path.join(W, n), encoding='utf-8'))
b, b2, man = J('blocks.json'), J('blocks2.json'), J('manifest.json')
app = J('out/appendix.json')
NOTES = dict(enumerate('''我想永远年轻（英语）。
龙舌兰日出、蓝色泻湖、性感海滩、螺丝起子、血腥玛丽、马里布日落、僵尸（均为鸡尾酒名）。
锈钉。
字面意思是“美国在思考疯牛策略”，指遏制疯牛病的行动方案。
布兰妮·斯皮尔斯给马口交。
《全球化及其不满》。
美国很好玩。
同样的狗屎，不同的一天！
同样的狗屎，不同的一夜！
“笨蛋，问题是经济”——比尔·克林顿的竞选口号。
上流社会。
上层老鼠。
在观者眼中。
理查德·瓦格纳，《尼伯龙根的指环》，《诸神的黄昏》。
《罗马的辉煌》《俄罗斯灵魂新修订史》《物种起源与同性恋》。
同样的什叶派，不同的战斗。
每个人的衣橱里都藏着一具自己的骷髅。
阴茎嫉妒。
别问她为什么非得这么自由……
合法目标。
“战争英雄或战争女英雄”的政治正确说法。
弗朗西斯·福山，《历史的终结》一书的作者。
他们踏着另一种鼓声前进……
我要去追随太阳，这就是我要做的事，努力把你忘掉……
我要追随太阳，直到时间尽头——我不再有痛苦，也不再有眼泪……
“夏日已至，日子悠然”——格什温歌剧《波吉与贝丝》中的摇篮曲。
vice versa 意为“反之亦然”，vice 意为“恶习”。
每个人都会杀死自己所爱之物。
小小的我？
能让人产生性趣的。
而你，你回答我：也许，也许，也许……
我无怨无悔。
“造反的小股东”。
安迪·沃霍尔，美国著名艺术家，波普艺术的奠基人。
马丁·沃尔夫，《全球化为什么可行》。
此处出售马列维奇。'''.split('\n'), 1))
assert len(NOTES) == 36
imgs, j = {}, -1
for x in b2:
    if x['k'] == 'img': imgs.setdefault(j, []).append(x['t'])
    else:
        j += 1; assert b[j] == x
def load(name):
    d = {}
    for line in open(os.path.join(W, 'out', name + '.txt'), encoding='utf-8'):
        if line.startswith('###'): break
        m = re.match(r'\[(\d+)\]\s?(.*)', line.rstrip('\n'))
        if m: d[int(m.group(1))] = m.group(2).strip()
    return d
first = [('00',0,11),('01',11,47),('02',48,107),('03',108,133),('04',134,168),('05a',169,311),('05b',311,404),('06',405,429),('07',430,498),('08',499,546),('09',547,662),('10',663,699)]
D = '零一二三四五六七八九'
def cn(n): return D[n] if n < 10 else ('' if n < 20 else D[n//10]) + '十' + (D[n%10] if n%10 else '')
chapters = [('专家评论', [first[0]])]
for n in range(1, 11): chapters.append(('第%s章' % cn(n), [f for f in first if f[0].rstrip('ab') == '%02d' % n]))
for n in range(11, 42): chapters.append(('第%s章' % cn(n), [(str(n), *man[str(n)])]))
seen = {}
def fix(t, page):
    t = escape(t, quote=False)
    def r(m):
        n = int(m.group(1)); seen.setdefault(n, page)
        return '<a class="nref" epub:type="noteref" href="notes.xhtml#n%d" id="r%d"><sup>[%d]</sup></a>' % (n, n, n)
    return re.sub(r'\[\[n(\d+)\]\]', r, t)
used, missing, pages = [], [], []
def pic(src): used.append(src); return '<div class="img"><img src="%s" alt=""/></div>' % src
for gi, (title, parts) in enumerate(chapters):
    page = 'c%02d.xhtml' % gi
    body = ['<h2 class="ch">%s</h2>' % title]
    for name, s, e in parts:
        tr = load(name)
        if b[s-1]['k'] == 'sub': body += [pic(p) for p in imgs.get(s-1, [])]
        for i, x in enumerate(b[s:e]):
            k = x['k']; t = tr.get(i)
            if k == 'br': body.append('<p class="gap">\u00a0</p>')
            elif k != 'title':
                if not t: missing.append((name, i)); t = '【缺译】'
                if k == 'epigraph': body.append('<div class="epi">%s</div>' % ''.join('<p class="v">%s</p>' % fix(v.strip(), page) for v in t.split(' / ')))
                elif k == 'text-author': body.append('<p class="author">%s</p>' % fix(re.sub(r'^—+\s*', '——', t) if gi < 2 else t, page))
                elif k in ('sub', 'v'): body.append('<p class="%s">%s</p>' % (k, fix(t, page)))
                else: body.append('<p%s>%s</p>' % (' class="em"' if x.get('em') and gi == 0 else '', fix(t, page)))
            body += [pic(p) for p in imgs.get(s+i, [])]
    pages.append((page, title, '\n'.join(body)))
def appendix(a):
    out = ['<h2 class="ch">%s</h2>' % a['title']] + (['<p class="sub">%s</p>' % a['sub']] if 'sub' in a else [])
    for p in a['p']:
        m = re.match(r'<img:(.*)>', p); out.append(pic(m.group(1)) if m else '<p>%s</p>' % escape(p, quote=False))
    return '\n'.join(out)
pages += [('facts.xhtml', '趣闻', appendix(app['facts'])), ('music.xhtml', '夜河柳影·原声音乐', appendix(app['music']))]
print('notes without anchor:', [n for n in NOTES if n not in seen])
pages.append(('notes.xhtml', '注释', '<h2 class="ch">注释</h2>\n' + '\n'.join('<aside epub:type="footnote" id="n%d"><p>%s %s</p></aside>' % (n, '<a href="%s#r%d">[%d]</a>' % (seen[n], n, n) if n in seen else '[%d]' % n, t) for n, t in NOTES.items())))
pages.insert(0, ('title.xhtml', '扉页', '<h1 class="t">狼人圣书</h1><p class="c">维克多·佩列文 著</p><p class="c">晋江风中译 · 全本</p>'))
css = '''body{font-family:serif;line-height:1.8;margin:0 1em;}
p{text-indent:2em;margin:0 0 .6em 0;text-align:justify;}
p.em{font-family:"KaiTi","STKaiti",serif;}
h2.ch{text-align:center;margin:2em 0 1.5em;}
p.sub{text-align:center;text-indent:0;margin:1em 0;font-weight:bold;}
div.epi{margin:1em 2em 0 4em;font-size:.95em;}
p.v{text-indent:0;margin:0 0 0 2em;} div.epi p.v{margin:0;}
p.author{text-align:right;text-indent:0;margin:.3em 2em 1.2em 0;}
p.gap{margin:.4em 0;}
div.img{text-align:center;margin:1em 0;} div.img img{max-width:100%;}
a.nref{text-decoration:none;} aside p{text-indent:0;}
h1.t{text-align:center;margin-top:30%;} p.c{text-align:center;text-indent:0;}'''
def xhtml(t, body): return '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="zh-CN" lang="zh-CN">\n<head><meta charset="utf-8"/><title>%s</title><link rel="stylesheet" href="style.css" type="text/css"/></head>\n<body>\n%s\n</body></html>' % (t, body)
bid = 'urn:uuid:' + str(uuid.uuid5(uuid.NAMESPACE_URL, 'pelevin-jjwx-full')); title = '狼人圣书（晋江风译本）'
nav = '<nav epub:type="toc" id="toc"><h2>目录</h2><ol>%s</ol></nav>' % ''.join('<li><a href="%s">%s</a></li>' % (f, t) for f, t, _ in pages)
ncx = '<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="%s"/></head><docTitle><text>%s</text></docTitle><navMap>%s</navMap></ncx>' % (bid, title, ''.join('<navPoint id="p%d" playOrder="%d"><navLabel><text>%s</text></navLabel><content src="%s"/></navPoint>' % (i, i+1, t, f) for i, (f, t, _) in enumerate(pages)))
X = 'application/xhtml+xml'
items = [('nav','nav.xhtml',X,' properties="nav"'),('ncx','toc.ncx','application/x-dtbncx+xml',''),('css','style.css','text/css',''),('cover','images/cover.jpg','image/jpeg',' properties="cover-image"'),('coverpage','cover.xhtml',X,'')]
images = sorted(set(used))
items += [('img%d' % i, p, 'image/jpeg', '') for i, p in enumerate(images)] + [('x%d' % i, p[0], X, '') for i, p in enumerate(pages)]
opf = '<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bid" xml:lang="zh-CN"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bid">%s</dc:identifier><dc:title>%s</dc:title><dc:creator>维克多·佩列文</dc:creator><dc:language>zh-CN</dc:language><meta property="dcterms:modified">2026-12-22T00:00:00Z</meta><meta name="cover" content="cover"/></metadata><manifest>%s</manifest><spine toc="ncx"><itemref idref="coverpage"/>%s</spine></package>' % (bid, title, ''.join('<item id="%s" href="%s" media-type="%s"%s/>' % i for i in items), ''.join('<itemref idref="x%d"/>' % i for i in range(len(pages))))
with zipfile.ZipFile(OUT, 'w') as z:
    z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
    w = lambda n, s: z.writestr(n, s, compress_type=zipfile.ZIP_DEFLATED)
    w('META-INF/container.xml', '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    for n, s in [('content.opf', opf), ('toc.ncx', ncx), ('style.css', css), ('nav.xhtml', xhtml('目录', nav)), ('cover.xhtml', xhtml('封面', '<div class="img"><img src="images/cover.jpg" alt="封面"/></div>'))]: w('OEBPS/' + n, s)
    for f, t, body in pages: w('OEBPS/' + f, xhtml(t, body))
    for p in images + ['images/cover.jpg']: z.write(os.path.join(OPS, p), 'OEBPS/' + p, compress_type=zipfile.ZIP_DEFLATED)
allimg = {'images/' + f for f in os.listdir(os.path.join(OPS, 'images'))}
print('missing', len(missing), missing[:20], '| images', len(used), 'unused', sorted(allimg - set(used))); print('pages', len(pages), OUT)
