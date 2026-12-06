from studio import *

def workflow(a,t):
    a.mono(30,48,'MORNING MISSION    /    PAYMENTS',18,BLUE)
    a.title(28,125,'Yesterday’s failed charges',64)
    a.txt(30,174,'“Pull the failed charges and brief #payments-oncall.”',28,SLATE)
    a.rect(29,213,1117,101,'#E9F4EF',9)
    a.mono(49,245,'RECALLED FROM MEMORY',17,GREEN)
    a.txt(49,288,'Executive format  ·  Outcome, amount, next action',31)
    a.rect(30,337,1115,194,NAVY,9)
    a.mono(52,376,'ZERO-SECRET PROXY   /   Stripe',18,ICE)
    a.mono(52,414,'GET /v1/charges   ·   filter: failed',22,WHITE)
    p=ease((t-2.2)/1.8)
    for x,n,label in [(50,f'{round(23*p)}','FAILED CHARGES'),(344,f'${4812.40*p:,.2f}','TOTAL AMOUNT'),(812,'0','KEYS EXPOSED')]:
        a.title(x,486,n,58,WHITE);a.mono(x+2,515,label,16,MINT)
    for j,(label,desc,stamp) in enumerate([('failed-payments.md','Executive brief drafted',5.2),('#payments-oncall','Brief posted to channel',8.1)]):
        x=30+j*565;p=ease((t-stamp)/.62)
        a.rect(x,561,549,119,mix('#EDF1F5','#D8EFE6',p),9,'#B8D0C9')
        a.mono(x+17,596,'DOCUMENT' if j==0 else 'CHANNEL',16,SLATE)
        a.txt(x+17,637,label,31)
        a.mono(x+17,665,desc if p>.5 else 'Queued',17,GREEN if p>.5 else SLATE)

def learning(a,t):
    a.mono(30,48,'L1 AGENT LEARNING    /    HABIT DISTILLATION',18,BLUE)
    a.title(28,125,'Keep the reporting style',65)
    a.txt(30,174,'Recurring choices become a reusable skill.',30,SLATE)
    for j,(s,detail) in enumerate([('Outcome first','Lead with impact'),('Amounts in context','Count and currency'),('One next action','Assign a follow-up')]):
        y=238+j*123;a.rect(31,y,386,90,'#EEF3F7',9,'#BDCDDA')
        a.txt(51,y+38,s,29);a.mono(51,y+68,detail,17)
        a.cable(419,y+45,588,404,t,BLUE,'#A6BDCD',j*.27)
    a.grad(579,224,563,365,GLASS,NAVY,13)
    a.mono(605,265,'ORNN  /  ENCRYPTED SKILL PROPOSAL',16,ICE)
    a.title(604,341,'SKILL.md',77,WHITE)
    for j,s in enumerate(['# Failed payment brief','1  Summarize impact','2  State count and amount','3  Name the next action']):
        a.mono(607,402+j*43,s,22,MINT if j==0 else WHITE)
    pinned=t>=16.45
    a.rect(580,616,562,65,GREEN if pinned else BLUE,8)
    a.txt(861,658,'Pinned to Finance' if pinned else 'Pin skill',29,WHITE,'body','center')
    u=ease((t-15.30)/1.15);px=1094-108*u;py=719-68*u
    a.poly([(px,py),(px+3,py+24),(px+10,py+17),(px+18,py+26),(px+23,py+22),(px+15,py+13),(px+25,py+11)],WHITE,0,True)
    if 16.45<=t<17.12:a.circ(px,py,5+31*ease((t-16.45)/.67),MINT,2)

def trust(a,t):
    revoked=t>=23.5
    a.mono(30,48,'TRUST FOUNDATION    /    DELEGATED REQUEST',18,BLUE)
    a.title(28,125,'Zero-secret trust',67)
    a.txt(30,176,'The agent carries identity and delegated scope.',29,SLATE)
    # Three transparent cutaway planes with independent request traces.
    for j,(token,scope) in enumerate([('X-NyxID-Identity-Token','Human identity'),('X-NyxID-Delegation-Token','Delegated scope')]):
        x=31+j*560;y=223
        for k in range(3,0,-1):
            a.rect(x+k*4,y+k*5,529,110,'#DFEBF1',7,'#ABBFCD')
        a.grad(x,y,529,110,'#F6FDFF','#D9EBF5',8)
        a.mono(x+18,y+40,scope.upper(),17,BLUE)
        a.txt(x+18,y+84,token,30,INK,'body',limit=494)
    a.mono(31,408,'0 PLAINTEXT SECRETS IN MODEL CONTEXT',19,BLUE)
    a.cable(38,438,1127,438,t,RED if revoked else GREEN,'#B3C9CC')
    if t<19:
        a.rect(30,466,1114,200,NAVY,12);return
    color=RED if revoked else GREEN
    a.rect(30,466,1114,200,color,12)
    a.title(52,572,'HTTP 401 REVOKED' if revoked else 'HTTP 200 OK',94,WHITE)
    a.mono(56,627,'ZERO LINGERING KEYS' if revoked else 'LIVE REQUEST STREAM',24,WHITE)
    a.spark(754,540,348,70,t,'#FFC1D2' if revoked else '#9BFAD8',1)
    if 23.5<=t<24.08:
        x=758+345*ease((t-23.5)/.58);a.line(x+65,474,x-36,655,ROSE,5)

def draw(a,t):
    a.chrome('NyxID','/assistant   /   Finance','The morning brief.','FINANCE  /  FINANCE DESK',t,28,'FINANCE  /  EXECUTIVE BRIEF  →  ORNN SKILL  →  TRUST FOUNDATION')
    a.panel(48,234,599,750,'MISSION TIMELINE',True)
    a.mono(72,338,'08:30 SGT',21,ICE);a.title(70,407,'Finance',71,WHITE)
    phases=[('01','Recall & query','Memory  →  Stripe'),('02','Draft & deliver','Document  →  Channel'),('03','Learn the routine','L1 learning  →  Ornn'),('04','Inspect access','Proxy  →  Service')]
    sel=0 if t<5 else 1 if t<11 else 2 if t<19 else 3
    for j,(n,label,route) in enumerate(phases):
        y=449+j*115;state=j<=sel
        a.rect(68,y,559,96,'#254259' if j==sel else '#152D42',8)
        a.circ(104,y+44,16,MINT if state else '#658090',1.6)
        a.mono(104,y+49,n,15,MINT if state else ICE,align='center')
        a.txt(143,y+40,label,29,WHITE);a.mono(144,y+73,route,17,ICE)
        if j==sel:a.spark(464,y+30,136,34,t,CYAN,j)
    a.rect(666,234,1206,750,WHITE,14,RULE)
    with a.clip(676,240,1186,735):
        for fn,pos in [(workflow,0),(learning,1),(trust,2)]:
            slide=ease((t-10.4)/.6)+ease((t-18.37)/.63)
            if abs(slide-pos)<1.001:
                with a.transform(680+(pos-slide)*1210,245):fn(a,t)
