import sys,json,re,difflib
sys.path.insert(0,'/home/user/nguquynh_tap2/PROJECT'); from tap2lib import *
T=json.load(open(f'{R}/work/timeline_tap2.json')); subs=[]
def ts(t): h=int(t//3600);m=int(t%3600//60);s=t%60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}'
for c in T['clips']:
    n=c['n']; raw=[r for r in TEXT[n].split() if norm(r)]; nm=[norm(r) for r in raw]; W=c['words']
    sm=difflib.SequenceMatcher(None,nm,[w['w'] for w in W],autojunk=False); m={b.a+i:b.b+i for b in sm.get_matching_blocks() for i in range(b.size)}
    S=[None]*len(raw); E=[None]*len(raw)
    for i,j in m.items(): S[i]=W[j]['s']; E[i]=W[j]['e']
    for i in range(len(raw)):               # nội suy chữ chưa khớp
        if S[i] is None:
            p=max([k for k in range(i) if S[k] is not None],default=None); q=min([k for k in range(i+1,len(raw)) if S[k] is not None],default=None)
            a=E[p] if p is not None else 0.0; b=S[q] if q is not None else c['d']; k0=(p+1) if p is not None else 0; k1=q if q is not None else len(raw)
            step=(b-a)/max(1,(k1-k0)); S[i]=a+(i-k0)*step; E[i]=S[i]+step
    cl=[];cur=[]
    for i,r in enumerate(raw):
        cur.append(i)
        if re.search(r'[,;:.!?…]["”»)]*$',r): cl.append(cur);cur=[]
    if cur: cl.append(cur)
    ch=[]
    for idx in cl:
        L=sum(len(raw[k])+1 for k in idx); parts=-(-L//38)
        if parts<=1: ch.append(idx); continue
        tgt=L/parts; acc=0; cur=[]
        for k in idx:
            cur.append(k); acc+=len(raw[k])+1
            if acc>=tgt and len(ch)>=0 and k!=idx[-1]: ch.append(cur);cur=[];acc=0
        if cur: ch.append(cur)
    for q,idx in enumerate(ch):
        a=S[idx[0]]-0.03; b=E[idx[-1]]+0.15
        if q+1<len(ch): b=min(b,S[ch[q+1][0]]-0.02)
        subs.append((c['pos']+max(0,a),c['pos']+min(c['d'],b),' '.join(raw[k] for k in idx)))
with open(f'{R}/work/tap2.srt','w',encoding='utf-8') as f:
    for k,(a,b,t) in enumerate(subs,1): f.write(f'{k}\n{ts(a)} --> {ts(b)}\n{t}\n\n')
json.dump([dict(a=a,b=b,t=t) for a,b,t in subs],open(f'{R}/work/subs_tap2.json','w'),ensure_ascii=False)
print(len(subs),'dòng phụ đề')
