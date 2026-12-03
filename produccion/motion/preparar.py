from pathlib import Path
import re,math,wave
import numpy as np
from escenas import E
P=Path(__file__).resolve().parent;F=P.parent/'final'; FPS=30
def tc(x):
 n=round(max(0,x)*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
def parse(x):
 h,m,s,ms=map(int,re.split('[:,]',x));return h*3600+m*60+s+ms/1000
head='''[Script Info]
Title: Modo Juego - Motion Premium
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Inter,48,&H00FFFFFF,&H00FFFFFF,&H0021170A,&H60100A0A,-1,0,0,0,100,100,0,0,4,0,8,2,120,120,67,1
Style: Counter,Inter,140,&H00FFFFFF,&H00FFFFFF,&H00D4B606,&H000A0A0F,-1,0,0,0,100,100,0,0,1,2,0,5,20,20,20,1
Style: Diagram,Inter,30,&H00D4B606,&H00FFFFFF,&H00D4B606,&H000A0A0F,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
lines=[]
for block in re.split(r'\n\s*\n',(F/'Subtitulos_Tipografia.srt').read_text().strip()):
 l=block.splitlines();a,b=l[1].split(' --> ');text=r'\N'.join(l[2:])
 text=re.sub(r'(?i)\b(modo juego|frametime|fps|gpu|cpu|ram|1 % bajo)\b',lambda m:r'{\c&HD4B606&}'+m.group(0)+r'{\c&HFFFFFF&}',text)
 effect=r'{\fad(140,100)\fscx98\fscy98\t(0,180,0.5,\fscx100\fscy100)}'
 lines.append(f'Dialogue: 5,{tc(parse(a))},{tc(parse(b))},Caption,,0,0,0,,{effect}{text}\n')
(P/'Subtitulos_Motion.ass').write_text(head+''.join(lines))
# Numbers are a graphic interpolation, not a time series or measurement.
extra=[]
lookup={e[3]:i for i,e in enumerate(E)}
nums={lookup['1280 × 960']:(900,0,'≈ ',''),lookup['1920 × 1080']:(740,0,'≈ ',''),lookup['1080p · CALIDAD BAJA']:(102.4,1,'',''),lookup['1080p · CALIDAD MEDIA']:(67.4,1,'',''),lookup['UNO POR CIENTO BAJO']:(1,0,'',' %'),lookup['DOS AJUSTES CAMBIADOS']:(10,0,'≈ ',' %')}
for idx,(value,dec,pre,post) in nums.items():
 start=E[idx][0]+.20;end=(E[idx+1][0] if idx+1<len(E) else 424.93)-.08
 steps=24;span=.8
 for j in range(steps):
  a=start+j*span/steps;b=min(end,start+(j+1)*span/steps)
  eased=1-(1-(j+1)/steps)**3;v=value*eased
  text=(f'{v:.1f}'.replace('.',',') if dec else str(round(v)))
  extra.append(f'Dialogue: 3,{tc(a)},{tc(b)},Counter,,0,0,0,,{{\\pos(1465,545)\\bord2\\blur1.5}}{pre}{text}{post}\n')
 extra.append(f'Dialogue: 3,{tc(start+span)},{tc(end)},Counter,,0,0,0,,{{\\pos(1465,545)\\bord2\\blur1.5}}{pre}{str(value).replace(".",",")}{post}\n')
# Bars use verified final values; growth is an animation, not measured intermediate data.
for title,values in [('1280 × 960',[.900]),('1920 × 1080',[.900,.740]),('1080p · CALIDAD BAJA',[102.4/110]),('1080p · CALIDAD MEDIA',[102.4/110,67.4/110])]:
 idx=lookup[title];start=E[idx][0]+.3;end=E[idx+1][0]-.08
 for j,v in enumerate(values):
  width=round(500*v);color='D4B606' if j==0 else 'F65C8B';y=615+j*33
  extra.append(f'Dialogue: 2,{tc(start+j*.2)},{tc(end)},Diagram,,0,0,0,,{{\\an7\\pos(1170,{y})\\1c&H{color}&\\fscx0\\t(0,850,0.4,\\fscx100)\\p1}}m 0 0 l {width} 0 {width} 15 0 15{{\\p0}}\n')
# Accent counters for the user's reported hardware, synchronized to each spoken value.
for start,end,value,y,suffix in [(396.96,407.75,16,440,' GB RAM'),(402.30,407.75,480,660,' GB SSD')]:
 for j in range(24):
  a=start+j*.8/24;b=start+(j+1)*.8/24;v=round(value*(1-(1-(j+1)/24)**3))
  extra.append(f'Dialogue: 3,{tc(a)},{tc(b)},Counter,,0,0,0,,{{\\pos(1465,{y})\\fs75\\bord1\\blur1}}{v}{suffix}\n')
 extra.append(f'Dialogue: 3,{tc(start+.8)},{tc(end)},Counter,,0,0,0,,{{\\pos(1465,{y})\\fs75\\bord1\\blur1}}{value}{suffix}\n')
# Question mark pulse is typography only: the frame stays fixed.
for start,end in [(0.19,5.35),(148.72,151.31)]:
 extra.append(f'Dialogue: 2,{tc(start+.65)},{tc(end)},Counter,,0,0,0,,{{\\pos(1780,295)\\fs95\\1c&HF65C8B&\\fscx90\\fscy90\\t(0,300,0.5,\\fscx110\\fscy110)\\t(300,700,0.5,\\fscx100\\fscy100)\\fad(180,150)}}?\n')
# A short violet edge flash marks chapters without flashing or moving the camera.
for t in [25.3,85.06,125.59,148.72,178.9,226.12,249.58,270.34,341.56,390.13,421.08]:
 extra.append(f'Dialogue: 1,{tc(t)},{tc(t+.32)},Diagram,,0,0,0,,{{\\an7\\pos(0,0)\\1c&HF65C8B&\\alpha&H70&\\fad(60,200)\\p1}}m 0 0 l 1920 0 1920 18 0 18{{\\p0}}\n')
# Illustrative frametime line: vector clipped in with smooth out easing.
for idx in [i for i,e in enumerate(E) if e[1]=='graph']:
 start=E[idx][0]+.35;end=E[idx+1][0]-.08
 pts=[]
 for k in range(75):
  x=1050+int(k*560/74);spike=sum(v*math.exp(-((k-p)/1.4)**2) for p,v in ([(17,68),(39,115),(59,72)] if E[idx][3]=='EL PROMEDIO NO CUENTA TODO' else [(12,95),(37,60),(63,108)]));y=int(620-3*math.sin(k*.7)-spike);pts.append((x,y))
 poly='m '+str(pts[0][0])+' '+str(pts[0][1])+' '+' '.join('l '+str(x)+' '+str(y) for x,y in pts)+' '+' '.join('l '+str(x)+' '+str(y+5) for x,y in reversed(pts))
 extra.append(f'Dialogue: 2,{tc(start)},{tc(end)},Diagram,,0,0,0,,{{\\an7\\pos(0,0)\\clip(1040,430,1041,700)\\t(0,1200,0.4,\\clip(1040,430,1620,700))\\1c&HD4B606&\\bord0\\p1}}{poly}{{\\p0}}\n')
(P/'video.ass').write_text(head+''.join(lines)+''.join(extra))
# Very soft synthesized transitions and click-like accents, under the original narration and music.
rate=48000;duration=424.94;n=round(duration*rate);out=np.zeros(n,dtype=np.float32)
chapters=[25.3,85.06,125.59,148.72,178.9,226.12,249.58,270.34,341.56,390.13,421.08]
for t in chapters:
 a=int(t*rate);dur=.28;tt=np.arange(int(rate*dur))/rate;env=np.sin(np.pi*np.minimum(tt/dur,1))**2
 # Filtered, tonal rise: gentle and deterministic, no broadband explosive transient.
 z=.013*env*(np.sin(2*np.pi*(220*tt+250*tt**2))+.35*np.sin(2*np.pi*400*tt));out[a:a+len(z)]+=z.astype(np.float32)
for i in nums:
 a=int((E[i][0]+.25)*rate);tt=np.arange(int(rate*.12))/rate;z=.010*np.exp(-tt*25)*np.sin(2*np.pi*750*tt);out[a:a+len(z)]+=z.astype(np.float32)
with wave.open(str(P/'sfx.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes((np.clip(out,-.95,.95)*32767).astype('<i2').tobytes())
print('subtitle cues',len(lines),'numeric frames',len(extra))
