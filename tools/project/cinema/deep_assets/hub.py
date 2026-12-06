from studio import *

SURFACES=[('CLI / IDE','/mcp'),('Web SDK','nyx-assistant-sdk'),('Mobile app','Native mobile'),('Wearable','NyxIDWatch'),('9 messaging channels','10 adapters'),('Voice hardware','nyxbot-voice'),('Local machine','nyxid node'),('CMA cloud sandbox','24/7 · 2.1s hot reload')]
SERVICES=[('Stripe','Payments','St'),('GitHub','Repositories','Gh'),('Document Workspace','Documents','Dw'),('Slack','Channels','Sl'),('Notion','Pages','N'),('Linear','Issues','Li'),('Figma','Design files','Fi'),('Supabase','Database','Su'),('Cloudflare','Infrastructure','Cf'),('Team calendar','Workplace','Ca'),('Telegram','Messaging','Tg'),('Discord','Channels','Di'),('Postgres','Database','Pg'),('Twilio','Messaging','Tw')]

def draw(a,t):
    a.chrome('NyxID','/assistant   /   Multi-surface hub','Everywhere access.','55 BUILT-IN SERVICES · 41 OPENAPI → MCP · 0 EXPOSED KEYS',t,24,'NYXID  /  SURFACES  →  IDENTITY  →  SERVICES VAULT')
    a.panel(48,234,1115,750,'CONNECTED SURFACES');a.grid(573,311,567,635)
    a.panel(1181,234,691,750,'SERVICES VAULT',True)
    cy=588
    for i,(name,sub) in enumerate(SURFACES):
        y=307+i*81
        pulse=(.5+.5*cos(t*1.47-i*.61))**3
        a.cable(530,y+29,853,cy,t,BLUE,'#A9C5D8',i*.115)
        a.rect(70,y,455,65,mix('#F7F9FC','#E0F0FF',pulse),9,'#D6E1E8')
        a.rect(81,y+8,49,49,WHITE,8,'#C9D9E7')
        a.icon(105,y+32,i,BLUE)
        a.txt(145,y+29,name,27);a.mono(145,y+51,sub,16)
        a.dot(497,y+31,t+i,GREEN)
    # Optical relay core; each packet converges on the same identity.
    a.cable(862,cy,1153,cy,t,BLUE,'#9AB9CE',.42)
    a.circ(858,cy,126,NAVY);a.circ(858,cy,132,'#A9BFCF',1.5)
    for j in range(52):
        ang=j*TAU/52
        a.line(858+cos(ang)*139,cy+sin(ang)*139,858+cos(ang)*(148 if j%4==0 else 142),cy+sin(ang)*(148 if j%4==0 else 142),'#8098AC',1.5)
    a.knot(858,cy,116,t)
    a.arc(858,cy,126,t*21,76,CYAN,4)
    a.title(858,817,'NyxID',58,INK,align='center');a.mono(858,854,'IDENTITY PROXY',18,BLUE,align='center')
    for x,num,label in [(1208,'55','SERVICES'),(1425,'41','OPENAPI → MCP'),(1660,'0','EXPOSED KEYS')]:
        a.title(x,394,num,97,WHITE);a.mono(x,423,label,17,ICE)
    a.line(1207,454,1844,454,'#43647B')
    # Continuous service scroll inside a clipped viewport.
    with a.clip(1205,466,642,487):
        offset=t*23
        for j in range(21):
            yy=467+68*j-offset
            if yy<395 or yy>958:continue
            name,kind,abbr=SERVICES[j%len(SERVICES)]
            glow=(wave(t*2-j*.9))**4
            a.rect(1207,yy,635,60,mix('#11283F','#194A63',glow),8)
            a.rect(1220,yy+9,43,42,'#254763',7);a.txt(1241,yy+38,abbr,24,WHITE,'body','center')
            a.txt(1280,yy+39,name,26,WHITE);a.mono(1590,yy+37,kind.upper(),15,ICE,limit=145)
            a.spark(1747,yy+17,58,25,t,CYAN,j);a.circ(1821,yy+29,4,MINT)
    a.rect(1852,476,3,459,'#304B60',1)
    a.rect(1851,477+ease(t/24)*243,5,137,ICE,2)
