from pathlib import Path
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np

root = Path(__file__).resolve().parent
frames = root / 'frames'
paper, ink, green = '#f5efe1', '#182e30', '#c5ee70'
def label(d, xy, s, size, color=ink, weight='Bold'):
    f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc',size,index=2)
    d.text(xy,s,font=f,fill=color,anchor='lt')

def soften(im):
    return im.resize((24,14),Image.Resampling.BOX).resize(im.size,Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(12))

def masked(im, poly):
    m = Image.new('L', im.size)
    ImageDraw.Draw(m).polygon(poly,fill=255)
    return Image.composite(im,soften(im),m.filter(ImageFilter.GaussianBlur(4)))

frames = frames / 'v4'
frames.mkdir(exist_ok=True)
titles = [
    ('我在手机上派活，Muse 操控云端 Codex', 'AI 指挥 AI，剪了这条视频'),
    ('麦克风通了，','语音能识别'),
    ('它在平板上回我',),
    ('但回复只能在平板上看，','扬声器还没声'),
    ('下期：微信小游戏', '备案卡在软著证书'),
]
for i,lines in enumerate(titles):
    overlay=Image.new('RGBA',(1080,1920))
    d=ImageDraw.Draw(overlay)
    label(d,(62,252),'我让 AI 帮我干活',38,paper)
    label(d,(737,258),'第 1 期  /  ESP32',30,paper)
    d.line((62,325,1018,325),fill=green,width=3)
    if i==0:
        label(d,(58,355),lines[0],55,paper)
        label(d,(58,437),lines[1],73,green)
        label(d,(62,554),'ESP32 小板子听得清，还不会回嘴',41,paper)
    for j,line in enumerate(lines if i else ()):
        label(d,(58,374+j*104),line,72 if i in (3,4) else 83,green if j else paper)
    d.rectangle((0,632,1079,636),fill=green)
    d.rectangle((0,1245,1079,1248),fill=ink)
    if i==2:
        # Typeset the two bubbles from dialogue-highlight.png for phone playback.
        d.rounded_rectangle((62,1290,1018,1624),24,fill=paper)
        label(d,(98,1324),'平板对话',34)
        d.rounded_rectangle((246,1380,980,1458),22,fill='#e8d8ab')
        label(d,(270,1400),'蝶你有什麽能聽到我的說話嗎',48)
        d.rounded_rectangle((98,1484,608,1588),24,fill=green)
        label(d,(128,1504),'老大，能听到。',64)
    overlay.save(frames/f'overlay-{i}.png')

# Only approved chat pixels enter either the foreground or the blurred fill.
with Image.open(root/'chat-screenshot.png') as chat:
    bubbles = chat.crop((674,231,1475,677))
    thumbnail = chat.crop((675,682,913,1104))
evidence = ImageOps.fit(bubbles.convert('RGB'), (1080,1920)).filter(ImageFilter.GaussianBlur(75))
evidence = Image.blend(evidence, Image.new('RGB', evidence.size, ink), 0.95)
d = ImageDraw.Draw(evidence)
label(d,(60,218),'Muse 聊天记录',41,paper)
d.line((60,295,1020,295), fill=green, width=3)
label(d,(58,345),'我就在手机上',73,paper)
label(d,(58,449),'这么派的活',83,green)
evidence.paste(bubbles.resize((1032,575),Image.Resampling.LANCZOS),(24,624))
evidence.paste(thumbnail.resize((240,426),Image.Resampling.LANCZOS),(44,1225))
label(d,(322,1308),'聊天里的 v3 成片',45,paper)
label(d,(322,1398),'“我就动了动嘴。”',63,green)
evidence.save(frames/'chat-evidence.png')

src=root/'source-demo.mp4'
decoder=sp.Popen(['ffmpeg','-v','error','-i',str(src),'-map','0:v','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
cmd=['ffmpeg','-y','-v','error','-filter_complex_threads','2','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r','30','-i','-','-i',str(src)]
for i in range(5): cmd+=['-i',str(frames/f'overlay-{i}.png')]
graph=('[0:v]split=2[bg][fg];[bg]scale=40:24,boxblur=4,scale=1080:1920,setsar=1,'
       'drawbox=c=0x10282a@0.77:t=fill[b];[fg]scale=1080:608,setsar=1[f];[b][f]overlay=0:637[v0];')
for i,(a,b) in enumerate([(0,3.4),(3.4,9.7),(9.7,13.5),(13.5,15.2),(15.2,19)]):
    graph+=f"[v{i}][{i+2}:v]overlay=enable='gte(t,{a})*lt(t,{b})'[v{i+1}];"
# Insert 120 still frames and exactly 192000 silent samples at source frame 102.
cmd+=['-loop','1','-framerate','30','-i',str(frames/'chat-evidence.png')]
graph+=("[v5]split[head][tail];[head]trim=end_frame=102,setpts=PTS-STARTPTS[h];"
        "[tail]trim=start_frame=102,setpts=PTS-STARTPTS[t];"
        "[7:v]trim=end_frame=120,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[e];"
        "[h][e][t]concat=n=3:v=1:a=0[out];"
        "[1:a]asplit[a0][a1];[a0]atrim=end_sample=163200,asetpts=PTS-STARTPTS[ah];"
        "[a1]atrim=start_sample=163200,asetpts=PTS-STARTPTS[at];"
        "anullsrc=r=48000:cl=mono,atrim=end_sample=192000[sil];"
        "[ah][sil][at]concat=n=3:v=0:a=1[aout]")
cmd+=['-filter_complex',graph,'-map','[out]','-map','[aout]','-c:v','libx264','-threads','4','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(root/'ep01-esp32-video-codex-v4.mp4')]
encoder=sp.Popen(cmd,stdin=sp.PIPE)
n=0
while True:
    raw=decoder.stdout.read(1280*720*3)
    if not raw: break
    im=Image.frombytes('RGB',(1280,720),raw)
    t=n/30
    if t<9.15:
        # Leave the desk and board visible below the three monitor boundaries.
        top=332 if t<1.23 else (154 if t<3 else 250)
        im=masked(im,[(0,575),(335,575),(335,top),(920,top),(920,460),(1280,460),(1280,720),(0,720)])
    elif t<9.7:
        im=soften(im)
    elif t>=15.2:
        # The blue LED anchors the board mask as the hand moves across the tablet.
        arr=np.asarray(im)[0:605,60:880].astype('int16')
        score=arr[:,:,2]-arr[:,:,0]
        y,x=np.unravel_index(np.argmax(score),score.shape)
        x+=60
        if t>=17:
            im=masked(im,[(x-320,max(0,y-48)),(x+35,max(0,y-44)),(x+120,720),(max(0,x-390),720)])
        else:
            im=masked(im,[(x-205,y-12),(x+12,y-9),(x+50,720),(max(0,x-420),720)])
    encoder.stdin.write(im.tobytes())
    n+=1
encoder.stdin.close()
assert decoder.wait()==0 and encoder.wait()==0 and n==554, n
