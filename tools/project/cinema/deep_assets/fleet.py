from studio import *

HOSTS=[('mac-studio-01','Host',4),('linux-gpu-04','SSH',11),('docker-sandbox','Container',8),('cloud-node-09','Noise XX',18)]
def topology(a,t):
    cx,cy=1186,588
    expanded=ease((t-7)/5.8)
    n=4+round(28*expanded)
    # Eight four-host branches. Each daemon terminates two client links.
    for j in range(32):
        group,k=divmod(j,4)
        order=k*8+group
        if order>=n:continue
        grow=ease((expanded*28+4-order)*1.5)
        ang=TAU*group/8+(k-1.5)*.093-.5*pi+.025*sin(t*.36)
        rx=(199+45*(k%2))*grow; ry=(164+29*(k%2))*grow
        x=cx+cos(ang)*rx;y=cy+sin(ang)*ry
        medx=cx+cos(ang)*106;medy=cy+sin(ang)*88
        col=CYAN if group%2==0 else '#8AB9FF'
        a.line(cx,cy,medx,medy,'#30506C',1.4);a.line(medx,medy,x,y,'#4A7188',1.2)
        u=(t*.37+j*.071)%1
        a.circ(medx+(x-medx)*u,medy+(y-medy)*u,2.5,col)
        for side in (-1,1):
            ax=ang+side*.039
            ox=cx+cos(ax)*(rx+52);oy=cy+sin(ax)*(ry+39)
            a.line(x,y,ox,oy,'#476878',1);a.rect(ox-3,oy-3,6,6,MINT,1.7)
        a.circ(x,y,5,GLASS);a.circ(x,y,5,col,2)
    a.circ(cx,cy,59,NAVY);a.circ(cx,cy,56,'#496985',1.5)
    a.arc(cx,cy,58,t*28,112,CYAN,3)
    a.mark(cx,cy,29,True)
    return n

def draw(a,t):
    a.chrome('heca','Studio   /   Fleet','A connected fleet.','32 DAEMON HOSTS · 64 CLIENT DEVICES',t,24,'FLEET  /  HOST DISCOVERY  →  ENCRYPTED RELAY  →  DETACHED SESSIONS')
    a.panel(48,234,659,751,'HOST SWITCHER')
    index=min(3,int(t/3));p=sum(ease((t-on)/.52) for on in (3,6,9))
    a.rect(67,321+p*111,620,96,'#DCEBFA',9,'#AECDE8')
    for j,(s,kind,ms) in enumerate(HOSTS):
        y=319+j*111;sel=j==index
        a.rect(82,y+18,55,55,BLUE if sel else '#E4ECF3',10)
        a.icon(109,y+46,[6,0,1,7][j],WHITE if sel else BLUE,.95)
        a.txt(155,y+43,s,35)
        a.mono(156,y+74,kind,18,BLUE if sel else SLATE)
        a.mono(648,y+55,f'{ms} ms',20,GREEN,align='right')
        if j<3:a.line(83,y+103,669,y+103,'#DFE6EB')
    a.line(75,788,681,788)
    a.mono(76,829,'RUNTIME ISOLATION',17,BLUE)
    for j,name in enumerate(['Host','macOS Sandbox','Docker','Podman']):
        a.chip(76+(j%2)*292,855+(j//2)*50,name,INK,'#E8EFF4',18)
    a.panel(726,234,1146,751,'ENCRYPTED RELAY TOPOLOGY',True)
    a.grid(748,318,1080,502,30,'#304759')
    n=topology(a,t)
    for j,(num,s) in enumerate([(n,'DAEMON HOSTS'),(n*2,'CLIENT DEVICES')]):
        x=1671;y=462+j*159
        a.title(x,y,f'{num:02}',94,WHITE,align='center');a.mono(x,y+34,s,17,ICE,align='center')
    a.mono(753,333,'wss://relay.heca.sh',19,ICE)
    a.mono(753,794,'Noise_XX_25519_ChaChaPoly_BLAKE2s',21,WHITE)
    a.chip(1611,765,'0 OPEN PORTS',MINT,'#244756')
    a.line(750,821,1847,821,'#3E5B71')
    restart=17<=t<19.25
    a.mono(752,860,'DAEMON '+('RESTARTING' if restart else 'ONLINE'),18,CYAN)
    a.txt(753,910,'Detached agents stay live',38,WHITE)
    a.mono(755,952,'DAEMON RESTART → DETACHED AGENTS STAY LIVE',17,ICE)
    for j in range(3):
        y=859+31*j;a.dot(1444,y,t+j,MINT);a.mono(1462,y+6,['CLI-A','CLI-B','ACP-04'][j],16,WHITE)
        a.spark(1580,y-10,246,23,t,MINT,j)
    if restart:a.rect(753,869,320*ease((t-17)/2.25),3,CYAN)
