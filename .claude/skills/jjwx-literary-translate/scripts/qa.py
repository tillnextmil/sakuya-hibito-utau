import re,os,sys
W=sys.argv[1]
def g(p): return {int(a):t for a,t in re.findall(r'^\[(\d+)\] ?(.*)$',open(p,encoding='utf-8').read().split('\n###')[0],re.M)}
for n in list(range(11,42)):
    p=f'{W}/out/{n}.txt'
    if not os.path.exists(p): print(n,'—'); continue
    s,o=g(f'{W}/src2/{n}.txt'),g(p)
    anc=lambda d:sorted(re.findall(r'\[\[n\d+\]\]',' '.join(d.values())))
    low=[(i,len(s[i]),len(o.get(i,''))) for i in s if len(s[i])>110 and len(o.get(i,''))/len(s[i])<.29]
    runs=[i for i,t in o.items() if re.search(r'(?:(?<=[。！？])[^。！？“”]{1,9}[。！？]){3,}',t)]
    half=[i for i,t in o.items() if re.search(r'[\u4e00-\u9fff][,;:?!]|[,;:?!][\u4e00-\u9fff]|[「」『』]',t)]
    cyr=[i for i,t in o.items() if re.search('[а-яА-Я]{3,}',t)]
    q=[i for i,t in o.items() if t.count('“')!=t.count('”')]
    bad=[i for i,t in o.items() if re.search('本姑娘|老娘|人家家',t)]
    print(n,'ok' if set(s)==set(o) and anc(s)==anc(o) else 'DIFF',round(sum(map(len,o.values()))/sum(map(len,s.values())),2),'low',low,'runs',runs,'half',half,'cyr',cyr,'quote',q,bad)
