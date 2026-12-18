from pathlib import Path
from functools import lru_cache
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
INK, PAPER, GREEN, SKY = '#182e30', '#f5efe1', '#c5ee70', '#bedfd9'
ORANGE = '#ffc39e'
@lru_cache(None)
def font(size, bold):
    weight = 'Bold' if bold else 'Regular'
    return ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc', size, index=2)

@lru_cache(None)
def coverage(path):
    ranges = subprocess.check_output(['fc-query','-i','2','--format','%{charset}',path],text=True)
    chars = set()
    for item in ranges.split():
        ends = item.split('-')
        chars.update(range(int(ends[0],16), int(ends[-1],16)+1))
    return chars

def txt(x,y,s,size,color=INK,bold=False):
    f = font(size,bold)
    assert all(ord(c) in coverage(f.path) for c in s), s
    box = d.textbbox((x,y),s,font=f,anchor='lt')
    assert 0 <= box[0] and box[2] <= 1040 and box[3] <= 1440, (s,box)
    d.text((x,y),s,font=f,fill=color,anchor='lt')

def line(points,color=INK,w=5):
    d.line(points,fill=color,width=w,joint='curve')
def rect(box,fill,edge=None,w=4,r=0):
    d.rounded_rectangle(box,r,fill,edge,width=w)
def circle(x,y,r,fill):
    d.ellipse((x-r,y-r,x+r,y+r),fill)
def panel(y,h,bg):
    rect((60,y,1020,y+h),bg,r=30)
    for x in range(90,1000,36):
        for yy in range(y+30,y+h-14,36):
            circle(x,yy,2,'#719087' if bg==INK else '#95aba0')
def head(x,y,scale=1):
    def pt(a,b): return (int(x+a*scale),int(y+b*scale))
    def block(a,b,c,e,fill,r):
        rect((*pt(a,b),*pt(c,e)),fill,INK,max(2,int(5*scale)),int(r*scale))
    block(-140,-100,140,100,GREEN,45)
    block(-108,-60,108,48,INK,34)
    for a in [-55,55]:
        circle(*pt(a,-8),int(13*scale),SKY)
    for a in [-55,-30,-5,20,45]:
        line([pt(a,70),pt(a+10,70)],INK,4)
def wave(x,y,c):
    for i,h in enumerate([9,20,35,15,56,36,64,24,43,18,9]):
        rect((x+i*14,y-h,x+i*14+6,y+h),c,r=3)
def speaker(x,y,k,color):
    pts=[(-50,-18),(-24,-18),(10,-48),(10,48),(-24,18),(-50,18)]
    d.polygon([(x+a*k,y+b*k) for a,b in pts],fill=color)
    line([(x+28*k,y-15*k),(x+54*k,y+15*k)],color,int(5*k))
    line([(x+54*k,y-15*k),(x+28*k,y+15*k)],color,int(5*k))

sections=['封面','桌面小家伙','已验证','还没通','外壳计划','以后想试','评论投票']
for n,section in enumerate(sections,1):
    im=Image.new('RGB',(1080,1440),PAPER)
    d=ImageDraw.Draw(im)
    txt(64,52,'我让 AI 帮我干活',34,bold=True)
    txt(788,56,'第 1 期  /  ESP32',28)
    line([(64,119),(1016,119)],w=3)
    txt(65,168,section,36,bold=True)
    if n==1:
        txt(60,252,'ESP32 小板子',104,bold=True)
        txt(62,404,'听得清，',110,bold=True)
        txt(62,548,'还不会回嘴。',110,bold=True)
        panel(730,456,INK)
        wave(118,950,GREEN)
        head(540,951,1.45)
        speaker(874,951,1.25,ORANGE)
        txt(65,1244,'一个项目一期，从这块小板子开始。',42)
    if n==2:
        txt(60,257,'想给桌上添个伴',91,bold=True)
        txt(66,413,'ATK-DNESP32S3 V1.3',52)
        panel(558,525,SKY)
        head(540,801,1.8)
        txt(87,1000,'外形构想',29)
        txt(64,1176,'想让它能听、能回话、能转头。',54,bold=True)
    if n==3:
        txt(60,251,'语音能传上去了',90,bold=True)
        for i,(a,b) in enumerate([('工厂固件已备份','刷坏了，还能刷回去。'),('固件已重刷','写进 ota_0 分区，回读验证通过。'),('心跳在线','能看到小板子的心跳。'),('麦克风收音清楚','我的声音能传上去。')]):
            y=450+i*213
            rect((60,y,1020,y+187),GREEN if i==3 else SKY,r=20)
            circle(120,y+65,29,INK)
            line([(105,y+65),(117,y+76),(137,y+52)],PAPER,6)
            txt(178,y+30,a,53,bold=True)
            txt(180,y+113,b,37)
    if n==4:
        txt(60,252,'轮到它回话……',93,bold=True)
        panel(460,555,INK)
        speaker(536,735,3.6,ORANGE)
        txt(64,1093,'板载扬声器还没声。',78,bold=True)
        txt(66,1225,'我说的话能传上去，它还不会回嘴。',43)
    if n==5:
        txt(60,250,'给它装个身体',98,bold=True)
        txt(64,407,'计划打印外壳，再用舵机带它转头。',44)
        panel(554,535,SKY)
        head(540,738,1.1)
        for yy in range(860,925,20):
            line([(540,yy),(540,yy+9)],w=4)
        rect((461,935,620,1002),INK,r=12)
        rect((420,1011,660,1036),GREEN,INK,r=8)
        txt(82,579,'转头结构示意',28)
        txt(65,1163,'手边的舵机   BDS300、SU400',49,bold=True)
        txt(65,1250,'3D 打印机      拓竹 A1',49)
    if n==6:
        txt(60,252,'还能怎么玩？',96,bold=True)
        rect((60,452,1020,817),GREEN,r=26)
        txt(100,503,'控灯',76,bold=True)
        txt(102,636,'用 PWM 调亮度',55)
        line([(673,682),(710,682),(710,573),(755,573),(755,682),(817,682),(817,573),(863,573),(863,682),(922,682)],w=8)
        rect((60,846,1020,1210),SKY,r=26)
        txt(100,900,'装轮子',76,bold=True)
        txt(102,1035,'当一辆小车',55)
        rect((690,980,919,1061),INK,r=24)
        for x in [738,872]:
            circle(x,1073,36,INK)
            circle(x,1073,14,SKY)
        txt(64,1260,'都还是想法，小车的驱动方式未定。',43)
    if n==7:
        txt(60,250,'先开口，还是转头？',85,bold=True)
        txt(65,411,'评论留 A 或 B，哪边票多我先干哪边。',44)
        for i,(a,b,c) in enumerate([('A','先修扬声器','让它开口回话'),('B','先做转头外壳','让它转过头来')]):
            y=544+i*255
            rect((60,y,1020,y+228),GREEN if i==0 else SKY,r=24)
            txt(99,y+44,a,116,bold=True)
            txt(264,y+38,b,68,bold=True)
            txt(267,y+145,c,40)
        line([(65,1126),(1015,1126)],w=3)
        txt(65,1171,'下期  /  第 2 期微信小游戏',51,bold=True)
        txt(65,1260,'备案卡在软著证书。',41)
    line([(64,1343),(1016,1343)],w=3)
    txt(65,1373,'ESP32 小板子   /   示意图文',27)
    txt(910,1370,f'{n:02d} / 07',28,bold=True)
    im.save(ROOT/f'{n:02d}.png')
