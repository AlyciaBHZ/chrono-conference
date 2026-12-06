from studio import *

def box(a,x,y,w,h,label,dark=False):
    a.rect(x+2,y+4,w,h,'#C5D4DE',9)
    a.rect(x,y,w,h,GLASS if dark else WHITE,9,'#B9CBD7')
    a.circ(x+16,y+19,4,CYAN if dark else BLUE)
    a.mono(x+29,y+25,label,16,ICE if dark else SLATE)
    a.line(x+12,y+35,x+w-12,y+35,'#345069' if dark else '#DDE5EB')

def browser(a,x,y,w,h,t):
    box(a,x,y,w,h,'DAEMON REMOTE BROWSER',True)
    a.rect(x+12,y+47,w-24,h-60,PAPER,5)
    a.mono(x+25,y+72,'PREVIEW  /  PAYMENTS',14,BLUE)
    a.title(x+25,y+116,'Charge recovery',43,INK)
    a.mono(x+25,y+145,'RETRY QUEUE',15)
    cw=w-65
    for i in range(24):
        bh=16+40*wave(i*.71+t*.49)+10*sin(i*.55)
        a.rect(x+25+i*cw/24,y+h-24-bh,cw/24-4,bh,BLUE if i%4 else GREEN,2)

def instruments(a,t):
    a.rect(0,0,1748,490,'#EFF5F9',13,'#A5BCCB')
    a.mono(19,31,'WORKSPACE  /  RELEASE STUDIO',18,BLUE)
    a.rect(16,48,485,424,'#E2ECF3',9,'#BBCCD8')
    a.mono(32,75,'AGENT PANELS',16)
    for j,(label,role) in enumerate([('CLI-A','Lead'),('CLI-B','Builder'),('CLI-C','Builder'),('ACP-04','Reviewer')]):
        y=91+j*91; box(a,32,y,453,77,label,j==0)
        col=WHITE if j==0 else INK
        a.txt(48,y+63,role,24,col)
        a.spark(234,y+42,188,24,t,CYAN if j==0 else BLUE,j)
    box(a,520,48,467,190,'NATIVE GPU TERMINAL',True)
    for i,s in enumerate(['$ git worktree list','release      main','payments     task/retry','ui           task/layout']):
        a.mono(538,118+i*31,s,17,MINT if i==0 else WHITE)
    box(a,520,253,225,216,'SHARED NOTE')
    for i,s in enumerate(['Ship retry UI','Keep a single','writer per job.']):
        a.txt(536,329+29*i,s,24 if i==0 else 20,INK if i==0 else SLATE)
    box(a,758,253,229,216,'VECTOR BOARD')
    a.grid(770,304,207,141,20)
    for j,(px,py) in enumerate([(800,342),(888,399),(952,313)]):
        if j:a.line(last[0],last[1],px,py,BLUE,3)
        a.rect(px-8,py-8,16,16,WHITE,2,BLUE);last=(px,py)
    browser(a,1006,48,405,234,t)
    box(a,1006,297,405,172,'CODE DIFF')
    a.mono(1021,367,'@@ retry claim @@',18,BLUE)
    a.mono(1021,401,'− read_then_write()',18,RED)
    a.mono(1021,435,'+ atomic_claim()',18,GREEN)
    box(a,1428,48,302,191,'AUTOMATION LOOP')
    a.arc(1494,156,32,t*55,285,BLUE,4);a.mono(1543,156,'VERIFY UI',19,INK);a.dot(1550,186,t)
    box(a,1428,253,302,216,'SCRATCH')
    for j,s in enumerate(['Retry policy','Re-run after claim.','Check narrow view.']):
        a.txt(1445,331+j*34,s,25 if not j else 20,INK if not j else SLATE)

def collaboration(a,t):
    a.rect(0,0,1748,490,'#EAF2F8',13,'#9AB4C8')
    a.mono(20,32,'WORKSPACE  /  TEAM DEPENDENCY GRAPH',18,BLUE)
    a.mono(1726,32,'ONE TASK · ONE GIT WORKTREE',18,SLATE,align='right')
    committee=t>=12.7;hand=t>=18.2;advisor=t>=21.1
    command='/heca-advisor' if advisor else '/heca-handoff' if hand else '/heca-committee' if committee else '/heca-team'
    a.grad(20,49,1708,87,GLASS,NAVY,9)
    a.title(40,112,command,53,WHITE)
    msg='Review the active worktree' if advisor else 'Transfer task/retry to CLI-B' if hand else 'Diagnose duplicate charge retries' if committee else 'Route lead, builders and reviewer'
    a.txt(588,104,msg,30,WHITE);a.chip(1519,74,'AUTO-ROUTE',MINT,'#234653')
    labels=['CLI-A','CLI-B','CLI-C'];roles=['Lead','Builder','Builder'];hosts=['mac-studio-01','linux-gpu-04','docker-sandbox']
    result=['Read races the claim','Two writers share a job','Claim must be atomic']
    for j in range(3):
        x=20+j*430; pop=ease((t-6.8-j*.45)/.72);y=165+48*(1-pop)
        box(a,x,y,399,176,labels[j],True)
        a.title(x+17,y+83,result[j] if committee else roles[j],34,WHITE,limit=363)
        a.mono(x+18,y+117,hosts[j],18,ICE)
        branch=['task/retry','task/layout','task/check'][j]
        if hand:branch=['handed off','task/retry','task/check'][j]
        a.chip(x+18,y+131,branch,MINT,'#244653',16)
    box(a,1310,165,418,176,'ACP-04  /  REVIEWER')
    a.title(1330,249,'Independent review',36)
    a.mono(1330,287,'AdvisorOf  →  CLI-B' if advisor else 'Observe build results',18,BLUE)
    a.spark(1330,301,357,25,t,GREEN)
    # Route between the bottom ports of the actual workspace panels.
    for j,(label,start,end,col) in enumerate([('Assignment',91,493,BLUE),('Committee',559,1010,'#167FAD'),('Handoff',232,650,'#037A61'),('AdvisorOf',1481,766,'#5A65A3')]):
        active=[True,committee,hand,advisor][j]
        yy=359+j*29
        ink=col if active else '#B6C7D0'
        a.line(start,343,start,yy,ink,1.7);a.line(end,343,end,yy,ink,1.7)
        a.circ(start,342,4,ink);a.circ(end,342,4,ink)
        a.line(start,yy,end,yy,ink,1.6)
        if active:a.cable(start,yy,end,yy,t*(1.5 if hand and j==2 else 1),col,'#90ADBE',j*.2)
        a.line(1538,yy,1559,yy,ink,2);a.mono(1574,yy+6,label,16,ink)
    if hand:
        u=ease((t-18.2)/1.8);a.chip(229+u*425,395,'task/retry',WHITE,GREEN,15)

def review(a,t):
    a.rect(0,0,1748,490,'#ECF2F6',13,'#A2B9C9')
    a.mono(19,33,'WORKSPACE  /  DELIVERY REVIEW',18,BLUE)
    for j,s in enumerate(['Agent Ready','In Progress','Review']):
        x=20+j*230;a.rect(x,53,217,410,'#DFE9F0',7)
        a.txt(x+15,89,s,25);a.line(x+15,105,x+200,105,'#B0C1CD')
    n=ease((t-23.95)/2.5)+ease((t-27.35)/2.4)
    x=33+230*n;a.rect(x+2,153,190,150,'#B8CBD9',8);a.rect(x,149,190,150,WHITE,8,BLUE)
    a.mono(x+13,180,'TASK / RETRY',16,BLUE);a.txt(x+13,218,'Atomic claim',25)
    a.mono(x+13,259,'CLI-B',16);a.dot(x+157,254,t)
    box(a,722,53,479,410,'TeamReviewPanel',True)
    a.mono(741,130,'@@ retry.rs  −2 +3 @@',18,ICE)
    for i,(s,c) in enumerate([('− if queued(job) {','#FFB8CA'),('−   dispatch(job);','#FFB8CA'),('+ if claim_once(job) {',MINT),('+   dispatch(job);',MINT),('+ }',MINT)]):
        a.mono(741,185+i*43,s,20,c)
    a.chip(742,403,'REVIEW HUNK',ICE,'#27475C')
    browser(a,1218,53,510,308,t)
    a.chip(1240,392,'VISUAL CHECK',GREEN,'#CEEDE2')
    a.txt(1240,449,'Retry layout verified',27)

def draw(a,t):
    a.chrome('heca','Studio   /   Canvas','Infinite spatial canvas.','6 PRIMARY CLI RUNTIMES + 21 ACP AGENTS = 27 AGENT CLASSES',t,32,'STUDIO  /  WORKSPACE  /  ORCHESTRATION')
    a.rect(48,234,1824,642,'#E0EAF2',13,'#ABBFCF')
    with a.clip(50,236,1820,636):
        a.grid(52,239,1818,637,24,'#A0B5C7')
        progress=ease((t-5.5)/3.4)+ease((t-22)/3.3)
        zoom=1-.09*sin(pi*ease((t-5.5)/3.4))-.09*sin(pi*ease((t-22)/3.3))
        camera=progress*1850 + 12*sin(t*.52)
        with a.transform(960,558,zoom):
            with a.transform(-874-camera,-245+5*sin(t*.66)):
                for j,fn in enumerate([instruments,collaboration,review]):
                    if abs(camera-1850*j)<1900:
                        with a.transform(1850*j,0):fn(a,t)
        a.chip(68,248,'CANVAS   /   '+('INSTRUMENTS' if progress<.5 else 'TEAM GRAPH' if progress<1.5 else 'REVIEW'),WHITE,NAVY,15)
        a.rect(1660,246,190,43,WHITE,5,'#AFC3CF')
        for j in range(3):a.rect(1672+j*57,257,47,20,'#D6E2EA',3)
        a.rect(1670+57*progress,254,52,26,None,3,BLUE)
    # The native dock is exactly 920 design pixels wide.
    a.grad(500,894,920,96,GLASS,DARK,20)
    for j in range(5):
        h=11+31*wave(t*5.4+j*1.24);a.rect(525+j*9,943-h/2,5,h,CYAN,2.5)
    a.mono(589,925,'ORCHESTRATOR DOCK',15,ICE)
    a.txt(589,961,'Ship feature & verify UI across 3 machines',30,WHITE)
    a.chip(1266,926,'VOICE LIVE',MINT,'#214854',15)
