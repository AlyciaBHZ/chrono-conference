from studio import *

SKILLS=[
 ('Acceptance criteria','acceptance-criteria-author','Engineering'),
 ('Adversarial verification','adversarial-verify','Review'),
 ('Release gate','deploy-gate','Delivery'),
 ('Repository digest','github-repo-digest','Engineering'),
 ('Finance supervisor','finance-supervisor','Finance'),
 ('Race policy review','deterministic-race-policy-review','Review'),
 ('Calendar operations','lark-calendar-ops','Workplace'),
 ('Budget variance','budget-variance','Finance'),
]
def plate(a,x,y,r,layer,t):
    depth=9;dy=r*.35;tilt=.11*sin(t*.34)
    pts=[(x-r,y-tilt*r),(x,y-dy),(x+r,y+tilt*r),(x,y+dy)]
    a.poly([pts[0],pts[3],pts[2],(x+r,pts[2][1]+depth),(x,pts[3][1]+depth),(x-r,pts[0][1]+depth)],'#4885A0',0,True)
    a.poly(pts,mix('#205677','#78CDDA',layer/5),0,True);a.poly(pts,'#B8EDF3',1.2,True)
    for i in range(1,8):
        u=i/8
        a.line(x-r*(1-u),pts[0][1]*(1-u)+pts[1][1]*u,x+r*u,pts[3][1]*(1-u)+pts[2][1]*u,'#7ABCCC',1)
    if layer==5:
        a.circ(x,y,9,MINT);a.circ(x,y,18,'#CEF9EE',1.5)

def draw(a,t):
    a.chrome('Ornn','Registry   /   Portable skills','Portable by design.','163 AUDITED SKILLS · 134 OPENAPI OPS · IMMUTABLE PINNING',t,22,'ACTIVE INTERNAL PRODUCTION · 361 NIGHTLIES · 46 RUST CRATES · 12,053 COMMITS / 60D')
    a.panel(48,234,758,748,'PORTABLE SKILL REGISTRY')
    a.title(71,391,'163',103,INK);a.txt(214,385,'audited skills',35)
    a.mono(74,432,'CATALOG  /  nyx-skills @ 25ef75934d',17,BLUE)
    with a.clip(69,461,714,497):
        scroll=t*10
        for i in range(10):
            yy=467+i*83-scroll
            if yy>970 or yy<368:continue
            title,slug,cat=SKILLS[i%len(SKILLS)];sel=(i==1)
            a.rect(71,yy,711,73,'#E3EEFC' if sel else '#F1F5F8',8)
            a.rect(83,yy+12,44,47,BLUE if sel else '#DEE8EF',5)
            a.poly([(94,yy+36),(104,yy+29),(116,yy+36),(104,yy+43),(94,yy+36)],WHITE if sel else SLATE,1.8)
            a.txt(143,yy+33,title,27);a.mono(143,yy+58,slug,16)
            a.mono(763,yy+45,cat.upper(),15,GREEN,align='right')
    a.panel(826,234,1046,748,'ENGINE TRANSFER    /    IMMUTABLE PINNING',True)
    a.grid(856,318,984,480,29,'#344B62')
    progress=ease((t-7)/4.4)
    a.mono(852,343,'REGISTRY SNAPSHOT',16,ICE)
    a.title(854,396,'Same revision, across engines',48,WHITE)
    # Separate out the pinned layers as the destination runtime attaches.
    for i in range(6):
        yy=645-i*(14+8*sin(pi*progress))+4*sin(.85*t+i*.15)
        plate(a,1074,yy,173,i,t)
    a.cable(1249,605,1526,501,t,CYAN,'#456379')
    a.cable(1249,605,1526,673,t,MINT if progress>.5 else CYAN,'#456379',.45)
    for j,(label,host) in enumerate([('CLI-A','mac-studio-01'),('CLI-B','linux-gpu-04')]):
        y=447+166*j;val=1-progress if j==0 else progress
        a.rect(1519,y,323,113,mix('#142D43','#20586B',val),10,mix('#446074',MINT,val))
        a.mono(1537,y+30,'ACTIVE ENGINE' if val>.5 else 'STANDBY',14,MINT if val>.5 else ICE)
        a.title(1534,y+72,label,44,WHITE);a.mono(1537,y+100,host,16,ICE)
    # The pinned package crosses between the runtime ports during the live swap.
    if 6.7<t<12.5:
        u=ease((t-7)/4.4)
        a.chip(1323+46*sin(pi*u),500+159*u,'PIN 0.1',WHITE,GREEN,15)
    a.chip(864,744,'PIN  /  adversarial-verify @ 0.1',MINT,'#204954',17)
    a.mono(1838,779,'134 OPENAPI OPS',16,ICE,align='right')
    a.line(850,808,1846,808,'#3B576C')
    a.title(851,892,'Zero reset.',75,WHITE)
    a.title(1195,892,'Taste compounds.',68,MINT)
    a.mono(855,943,'PINNED SKILLS  /  WORKING STANDARDS  /  TEAM PLAYBOOKS',18,ICE)
