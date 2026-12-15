"""Hushfield audio audit. python analyze.py <studio log> <outdir> <volumes.json>
Reads AUD| lines printed by the Studio AudioAnalyzer capture; writes one spectrogram per sound, a contact sheet and metrics.csv."""
import sys,json,math,csv,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
log,out,volf=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
vols=json.load(open(volf)); raw={};edges=None;info={}
for l in open(log,encoding='utf-8',errors='replace'):
    i=l.find('AUD|')
    if i<0: continue
    p=l[i:].rstrip('\r\n').split('|',3)
    if p[1]=='EDGES': edges=[int(x) for x in p[2].split(',')]; raw={};info={}
    elif p[1]=='END': info[p[2]]=p[3].split('|')
    elif len(p)<4: continue
    else: raw.setdefault(p[1],[]).append((int(p[2]),p[3]))
e=np.array(edges,float); bw=24000/512
lo=(e[:-1]-1)*bw; hi=(e[1:]-1)*bw; fc=np.sqrt(np.maximum(lo,20)*hi)
def kw(f): # K-weighting (BS.1770) magnitude approx, dB
    hp=20*math.log10((f/38.1)**2/math.sqrt((1-(f/38.1)**2)**2+(f/38.1/0.5)**2))
    sh=4/(1+(1500/f)**3.2); return hp+sh
K=np.array([kw(f) for f in fc])
P=lambda s:10**((np.frombuffer(s.encode('latin1'),np.uint8).astype(float)-125)/10)
cm=np.array([(8,8,20),(50,20,90),(150,40,100),(230,100,40),(255,200,70),(255,255,230)],float)
def col(x):
    x=np.clip(x,0,1)*(len(cm)-1); i=np.minimum(x.astype(int),len(cm)-2); t=(x-i)[...,None]; return (cm[i]*(1-t)+cm[i+1]*t).astype(np.uint8)
font=ImageFont.truetype('arial.ttf',13); big=ImageFont.truetype('arialbd.ttf',15)
rows=[];tiles=[]
for name,ch in raw.items():
    T=[];R=[];Pk=[];S=[]
    for _,txt in sorted(ch):
        for fr in txt.split(' '):
            a=fr.split('~',1)
            if len(a)<2 or len(a[1])<len(fc)+3: continue
            T.append(float(a[0]));b=a[1];R.append(P(b[0])[0]);Pk.append(P(b[1])[0]);S.append(P(b[3:3+len(fc)]))
    T=np.array(T);R=np.array(R);Pk=np.array(Pk);S=np.array(S)
    s=np.where(S<=1.01e-9,0,S); tot=s.sum(1); w=(s*10**(K/10)).sum(1)
    L=np.where(tot>0,R*w/np.maximum(tot,1e-12),0)
    g=L[L>1e-7]; g=g if len(g) else np.array([1e-9]); g=g[g>g.mean()*0.1]
    loud=-0.69+10*math.log10(g.mean())
    sp=s[R>R.max()*0.01].mean(0); sp=sp/max(sp.sum(),1e-12)
    band=lambda a,b:100*sp[(fc>=a)&(fc<b)].sum()
    cen=2**(sp*np.log2(fc)).sum()
    kk=sp*10**(K/10); kk/=kk.sum(); harsh=100*kk[(fc>=2000)&(fc<6500)].sum()
    v=vols.get(name,{}).get('v',1); rg=vols.get(name,{}).get('at',1)
    g2=20*math.log10(max(v*rg,1e-4)); pk=10*math.log10(max(Pk.max(),1e-9))
    rows.append(dict(sound=name,secs=info[name][0],raw_LUFS=round(loud,1),raw_peak=round(pk,1),game_vol=v,game_LUFS=round(loud+g2,1),game_peak=round(pk+g2,1),centre_Hz=round(cen),low_pct=round(band(0,200)),harsh_pct=round(harsh),air_pct=round(band(6500,24001))))
    W,H=420,170; im=Image.new('RGB',(W+60,H+62),(18,18,22)); d=ImageDraw.Draw(im)
    tx=np.linspace(0,T[-1],W); ti=np.clip(np.searchsorted(T,tx),0,len(T)-1)
    fy=np.geomspace(20000,40,H); fi=np.clip(np.searchsorted(hi,fy),0,len(fc)-1)
    db=10*np.log10(np.maximum(s/np.maximum(1,(hi-lo)/bw),1e-12))
    im.paste(Image.fromarray(col((db[ti][:,fi].T+95)/75)),(50,28))
    d.text((8,6),name,font=big,fill='white'); r=rows[-1]
    d.text((180,7),f"in game {r['game_LUFS']} LUFS  peak {r['game_peak']} dB  harsh {r['harsh_pct']}%",font=font,fill=(200,200,200))
    for f,t in((100,'100'),(1000,'1k'),(4000,'4k'),(10000,'10k')):
        y=28+int(H*math.log(20000/f)/math.log(500)); d.text((14,y-8),t,font=font,fill=(170,170,170)); d.line((44,y,50,y),fill=(170,170,170))
    for k in range(5): d.text((48+k*(W-30)/4,H+32),f"{T[-1]*k/4:.1f}s",font=font,fill=(170,170,170))
    im.save(f'{out}/{name}.png'); tiles.append(im)
c=3; w,h=tiles[0].size
for pg in range(0,len(tiles),21):
    t=tiles[pg:pg+21]; sh=Image.new('RGB',(w*c,h*math.ceil(len(t)/c)))
    for i,x in enumerate(t): sh.paste(x,(i%c*w,i//c*h))
    sh.save(f'{out}/_sheet{pg//21+1}.png')
rows.sort(key=lambda r:-r['game_LUFS'])
with open(f'{out}/metrics.csv','w',newline='') as f: q=csv.DictWriter(f,rows[0].keys()); q.writeheader(); q.writerows(rows)
print('\t'.join(rows[0])); [print('\t'.join(map(str,r.values()))) for r in rows]
