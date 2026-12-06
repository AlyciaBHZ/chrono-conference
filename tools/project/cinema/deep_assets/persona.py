from studio import *

TEAM=[('NyxBot','Resident coordinator','N'),('Specialist','Research desk','L'),('Coordinator','Queue triage','D'),('Editorial','Publishing desk','B'),('Finance','Finance desk','F')]
def sigil(a,x,y,r,t,j):
    colors=[('#153251',CYAN),('#19376D','#9DCEFF'),('#114453','#93EEE5'),('#263772','#C3C6FF'),('#164C49',MINT)]
    base,accent=colors[j];a.circ(x,y,r,base)
    with a.clip(x-r,y-r,2*r,2*r):
        for i in range(9):
            points=[]
            for k in range(61):
                u=k*TAU/60;rad=r*(.44+.19*sin((2+j%3)*u+.2*i+t*.36)+.018*i)
                points.append((x+rad*cos(u+.07*i),y+rad*sin(u+.07*i)))
            a.poly(points,mix(base,accent,.40+.06*i),1.1 if r<60 else 1.8)
def overview(a,t):
    sigil(a,200,177,101,t,1)
    a.mono(355,109,'DISPLAY NAME',17,BLUE);a.title(352,190,'Specialist',92)
    a.mono(358,231,'Research desk   /   Persistent specialist',20)
    a.line(24,304,1250,304)
    a.mono(26,348,'PERSONA',18,BLUE)
    a.txt(26,401,'Warm, concise, executive clarity.',47)
    a.txt(26,446,'Tone only. Never overrides security.',27,SLATE)
    a.line(24,478,1250,478)
    a.mono(26,521,'VOICE INSTRUCTIONS',18,BLUE)
    a.txt(26,570,'Lead with the outcome. Pause before the numbers.',31)
    for i,s in enumerate(['Web','Mobile','Hardware']):
        x=29+i*189;a.chip(x,603,s,BLUE,'#E3EEFF',18)
    for j in range(46):
        h=8+41*abs(sin(t*3.4+j*.41)*cos(j*.20))
        a.rect(833+j*8,536-h/2,4.3,h,BLUE if j%3 else GREEN,2)

def memory(a,t):
    learned=ease((t-14.3)/.7)
    a.mono(26,62,'AGENT MEMORY  /  MemoryNote',18,BLUE)
    a.title(25,126,'What Specialist remembers',56)
    a.chip(728,81,'ZERO SESSION RESET · 50 PERSISTENT NOTES',MINT,NAVY,18)
    a.rect(26,149,656,274,'#F0F5FA',9,'#CADAE8')
    notes=['SGT · Begin the brief at 08:30','English · Prefer short sentences','Payments · Counts before detail','Organization · Use #payments-oncall','Format · Outcome, amount, next action']
    for j,s in enumerate(notes):
        y=162+j*50
        if j==4:
            a.rect(35,y-1,637,45,mix('#F0F5FA','#C8F1E5',learned),5)
            if not learned:s='Available memory slot'
        a.mono(48,y+29,f'{j+1:02}',17,BLUE)
        a.txt(93,y+30,s,24,INK)
    a.mono(719,183,'50 PERSISTENT SLOTS',17)
    for j in range(50):
        row,col=divmod(j,10);x=717+col*51;y=198+row*44
        active=j<4 or (j==4 and learned>.5)
        a.rect(x,y,44,35,GREEN if j==4 and active else BLUE if active else '#E4ECF1',5)
        a.mono(x+22,y+24,f'{j+1:02}',15,WHITE if active else SLATE,align='center')
    a.line(25,449,1250,449)
    # Each target receives the same note on the same delivery tick.
    a.mono(26,487,'CROSS-CHANNEL RECALL',16,BLUE)
    start=26
    for j,(s,sub) in enumerate([('Telegram','Morning voice'),('IDE','In context'),('Web Console','In context'),('Wearable','In context')]):
        x=start+319*j
        if j:a.cable(x-68,548,x,548,t,GREEN,'#A9C6C4',j*.26)
        a.rect(x,508,250,79,'#E6F5EF' if learned else '#F1F5F7',8,'#BAD5D1')
        a.txt(x+15,542,s,28);a.mono(x+15,570,sub,16,GREEN)
        if learned:a.dot(x+219,547,t)
    a.mono(26,631,'PRIVACY ISOLATION',16)
    for x,s in [(26,'Owner Private'),(408,'Published Team'),(788,'Per-Recipient Private Notes')]:
        a.line(x,650,x,679,BLUE,3);a.txt(x+13,674,s,23)

def privacy(a,t):
    a.mono(26,54,'AGENT MEMORY  /  PRIVACY ISOLATION',18,BLUE)
    a.title(24,119,'Who remembers what?',58)
    labels=[('Owner Private','Specialist remembers your private briefing style.'),('Published Team','Team members share the handoff format.'),('Per-Recipient Private Notes','Each recipient keeps their own preferences.')]
    selected=0 if t<23.8 else 1 if t<26.3 else 2
    for j,(label,desc) in enumerate(labels):
        y=155+122*j;active=j==selected
        a.rect(26,y,1224,100,'#DBECFA' if active else '#F1F5F8',9,'#BAD0DF')
        a.rect(46,y+18,66,64,NAVY if active else '#DDE7EF',8)
        for k in range(3):
            a.arc(79,y+50,10+k*6,t*(14+k*3)+k*55,140,CYAN if active else SLATE,2)
        a.txt(135,y+45,label,32);a.txt(136,y+78,desc,22,SLATE)
        a.mono(1223,y+62,['OWNER','SHARED','RECIPIENT'][j],18,BLUE,align='right')
    a.rect(26,543,1224,107,NAVY,10)
    a.mono(45,580,'USER AWARENESS',17,ICE)
    a.txt(45,622,'SGT timezone   ·   English   ·   Personal vs. organization boundary',31,WHITE)
    a.chip(27,645,'ZERO SESSION RESET · 50 PERSISTENT NOTES',GREEN,'#DAF2E8',16)

def draw(a,t):
    a.chrome('NyxID','/assistant   /   Agent details','A memory of its own.','PERSISTENT TEAM  /  AGENT DETAILS',t,30,'AWARENESS  /  SGT TIMEZONE  ·  PREFERRED LANGUAGE  ·  PERSONAL VS. ORG BOUNDARY')
    a.panel(48,234,477,750,'PERSISTENT TEAM',True)
    a.title(71,367,'Specialists',56,WHITE);a.mono(73,402,'UP TO 32 SPECIALISTS',17,ICE)
    for j,(s,role,letter) in enumerate(TEAM):
        y=429+j*100
        a.rect(68,y,438,84,'#25465F' if j==1 else '#142D43',9)
        if j==1:a.rect(69,y+10,4,63,CYAN,2)
        sigil(a,113,y+43,28,t,j)
        a.txt(163,y+38,s,29,WHITE);a.mono(163,y+65,role,17,ICE);a.dot(476,y+43,t+j,MINT)
    a.panel(543,234,1329,750,'AGENT DETAILS    /    LUNA')
    tabs=['Overview','Access','Skills','Agent Memory','Channels'];xs=[574,776,945,1101,1380]
    u=ease((t-10.65)/1.30)
    for j,(x,s) in enumerate(zip(xs,tabs)):
        a.txt(x,332,s,24,BLUE if j==(3 if u>.5 else 0) else SLATE)
    a.rect(574+(1101-574)*u,347,104+62*u,4,BLUE,2)
    with a.clip(561,357,1293,621):
        with a.transform(564-1320*u,358,.91):
            if u<1:overview(a,t)
        with a.transform(563+1320*(1-u),359,.91):
            if u>0:
                p=ease((t-20.4)/1.1)
                with a.clip(0,0,1418,682):
                    if p<1:
                        with a.transform(0,-706*p):memory(a,t)
                    if p>0:
                        with a.transform(0,706*(1-p)):privacy(a,t)
