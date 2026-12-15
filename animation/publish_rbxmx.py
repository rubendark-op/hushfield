"""Builds out/<Name>.rbxmx (KeyframeSequence) from export/<Name>.json for Open Cloud Animation upload.
   python publish_rbxmx.py   (run from anywhere; same joint math as AnimBuilder)"""
import json, sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE,"out"),exist_ok=True)
KC = {"HushWalk":15,"HushIdle":31,"HushTalk":25,"HushShadeEyes":31,"HushWait":51,"HushWring":41,"HushArmsCrossed":22,"HushFidget":31,"HushSwingSit":21,"HushRun":21,"HushCrawlIdle":41,"HushCrawl":19,"HushClimb":15,"HushSwimIdle":31,"HushSwim":22}
PRI = {"Idle":0,"Movement":1,"Action":2}
def mm(a,b): return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def cf(px,py,pz,R): return [[R[0][0],R[0][1],R[0][2],px],[R[1][0],R[1][1],R[1][2],py],[R[2][0],R[2][1],R[2][2],pz],[0,0,0,1]]
def inv(m):
    R=[[m[j][i] for j in range(3)] for i in range(3)]
    p=[-sum(R[i][k]*m[k][3] for k in range(3)) for i in range(3)]
    return cf(p[0],p[1],p[2],R)
def quat(w,x,y,z):
    return [[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
def c0(p,r): return cf(p[0],p[1],p[2],r)
C0={"Root":c0((0,0,0),[[-1,0,0],[0,0,1],[0,1,0]]),"Neck":c0((0,1,0),[[-1,0,0],[0,0,1],[0,1,0]]),
"RightShoulder":c0((1,.5,0),[[0,0,1],[0,1,0],[-1,0,0]]),"LeftShoulder":c0((-1,.5,0),[[0,0,-1],[0,1,0],[1,0,0]]),
"RightHip":c0((1,-1,0),[[0,0,1],[0,1,0],[-1,0,0]]),"LeftHip":c0((-1,-1,0),[[0,0,-1],[0,1,0],[1,0,0]])}
PART={"Root":"Torso","Neck":"Head","RightShoulder":"Right Arm","LeftShoulder":"Left Arm","RightHip":"Right Leg","LeftHip":"Left Leg"}
ORDER=["Root","Neck","RightShoulder","LeftShoulder","RightHip","LeftHip"]
def transform(j,q,off):
    c=C0[j]; pv=[c[i][3] for i in range(3)]
    I=[[1,0,0],[0,1,0],[0,0,1]]
    tp=mm(mm(cf(pv[0]+off[0],pv[1]+off[1],pv[2]+off[2],I),cf(0,0,0,quat(*q))),cf(-pv[0],-pv[1],-pv[2],I))
    return mm(mm(inv(c),tp),c)
def cfxml(m):
    t=["X","Y","Z"]; s="".join("<%s>%.9g</%s>"%(t[i],m[i][3],t[i]) for i in range(3))
    for i in range(3):
        for j in range(3): s+="<R%d%d>%.9g</R%d%d>"%(i,j,m[i][j],i,j)
    return '<CoordinateFrame name="CFrame">'+s+'</CoordinateFrame>'
def pose(name,m,w,kids=""):
    return '<Item class="Pose"><Properties>%s<token name="EasingDirection">0</token><token name="EasingStyle">0</token><string name="Name">%s</string><float name="Weight">%g</float></Properties>%s</Item>'%(cfxml(m),name,w,kids)
def keyframe(t,fr):
    ident=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
    kids=""
    for j in ORDER[1:]:
        kids+=pose(PART[j],transform(j,fr[j],fr.get(j+"Pos",(0,0,0))),1)
    torso=pose("Torso",transform("Root",fr["Root"],fr["RootPos"]),1,kids)
    hrp=pose("HumanoidRootPart",ident,0,torso)
    return '<Item class="Keyframe"><Properties><string name="Name">Keyframe</string><float name="Time">%.9g</float></Properties>%s</Item>'%(t,hrp)
ONLY=sys.argv[1].split(",") if len(sys.argv)>1 else None
# idle variants (2026-12-14): one key every 3 frames (10 per second) keeps the snappy hits
for _n in ("HushLookAround","HushStretch","HushHipsTap","HushYawn","HushScratchHead","HushSkyGlance","HushHugSelf","HushLaugh"):
    if os.path.exists(os.path.join(HERE,"export","%s.json"%_n)):
        KC[_n]=len(json.load(open(os.path.join(HERE,"export","%s.json"%_n)))["frames"])//3+1
for name,n in KC.items():
    if ONLY and name not in ONLY: continue
    d=json.load(open(os.path.join(HERE,"export","%s.json"%name))); F=d["frames"]; L=len(F)
    assert L%(n-1)==0 or (L)%(n-1)==0,(name,L,n)
    step=L//(n-1) if d["loop"] else None
    idx=list(range(0,L,step))
    body="".join(keyframe(i/30,F[i]) for i in idx)
    if d["loop"]: body+=keyframe(L/30,F[0])
    x='<roblox version="4"><Item class="KeyframeSequence" referent="RBX0"><Properties><bool name="Loop">%s</bool><string name="Name">%s</string><token name="Priority">%d</token><float name="AuthoredHipHeight">2</float></Properties>%s</Item></roblox>'%("true" if d["loop"] else "false",name,PRI[d["priority"]],body)
    open(os.path.join(HERE,"out","%s.rbxmx"%name),"w").write(x)
    print(name,L,step,len(idx)+1,os.path.getsize(os.path.join(HERE,"out","%s.rbxmx"%name)))
