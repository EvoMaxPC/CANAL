from pathlib import Path
import sys,math,re
P=Path(__file__).resolve().parent;root=P.parent.parent;sys.path.insert(0,str(P.parent/'motion'));from escenas import E
src=(P.parent/'final/Subtitulos_Motion_Premium.ass').read_text(encoding='utf8')
# Reuse only subtitle events; visual data events are authored below for the new layout.
pos=src.index('[Events]');prefix=src[:pos];ev=src[pos:];lines=ev.splitlines();events=[x+'\n' for x in lines if x.startswith('Dialogue:')]
prefix=prefix.replace('Title: Modo Juego - Motion Premium','Title: Modo Juego - gráficos AAA')
base=prefix+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
(P/'subtitulos.ass').write_text(base+''.join(events),encoding='utf8')
def tc(x):
 n=round(max(0,x)*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
lookup={e[3]:i for i,e in enumerate(E)};extra=[]
# Numerical values are disclosed source results, not invented benchmarks. Animation only interpolates the final value.
sets={
 '1280 × 960': [('1280 × 960',900.1)],
 '1920 × 1080': [('1280 × 960',900.1),('1920 × 1080',740.5)],
 '1080p · CALIDAD BAJA': [('1080p BAJA',102.4)],
 '1080p · CALIDAD MEDIA': [('1080p BAJA',102.4),('1080p MEDIA',67.4)]}
for title,values in sets.items():
 i=lookup[title];start=E[i][0]+.3;end=E[i+1][0]-.07;maxv=1000 if '×' in title else 110
 for j,(label,value) in enumerate(values):
  # right aligned number, horizontal bar with out-eased reveal; source/model appears in background.
  y=[450,650][j];width=round(780*value/maxv);color='D4B606' if j==0 else 'F65C8B';a=start+j*.18
  extra.append(f'Dialogue: 2,{tc(a)},{tc(end)},Diagram,,0,0,0,,{{\\an7\\pos(620,{y})\\1c&H{color}&\\fscx0\\t(0,1050,0.45,\\fscx100)\\p1}}m 0 0 l {width} 0 {width} 23 0 23{{\\p0}}\n')
  for k in range(24):
   s=a+k*.8/24;u=min(end,a+(k+1)*.8/24);v=value*(1-(1-(k+1)/24)**3)
   extra.append(f'Dialogue: 3,{tc(s)},{tc(u)},Counter,,0,0,0,,{{\\pos(1640,{y})\\fs92\\bord1\\blur1}}{str(round(v,1)).replace(".",",")}{{\\fs44}} FPS\n')
  extra.append(f'Dialogue: 3,{tc(a+.8)},{tc(end)},Counter,,0,0,0,,{{\\pos(1640,{y})\\fs92\\bord1\\blur1}}{str(value).replace(".",",")}{{\\fs44}} FPS\n')
# User report is a testimonial; an animated value never implies causal proof.
i=lookup['DOS AJUSTES CAMBIADOS'];start=E[i][0]+.35;end=E[i+1][0]-.08
for k in range(24):
 a=start+k*.8/24;b=start+(k+1)*.8/24;v=round(10*(1-(1-(k+1)/24)**3))
 extra.append(f'Dialogue: 3,{tc(a)},{tc(b)},Counter,,0,0,0,,{{\\pos(1390,540)\\fs170\\bord1\\blur1}}≈ {v} %\n')
extra.append(f'Dialogue: 3,{tc(start+.8)},{tc(end)},Counter,,0,0,0,,{{\\pos(1390,540)\\fs170\\bord1\\blur1}}≈ 10 %\n')
# Frametime traces: two different conceptual waveforms, revealed by a growing clip.
for i,e in enumerate(E):
 if e[1]!='graph':continue
 start=e[0]+.35;end=E[i+1][0]-.08;points=[]
 peaks=[(19,75),(56,125),(90,65)] if e[3]=='EL PROMEDIO NO CUENTA TODO' else [(25,120),(62,55),(98,95)]
 for k in range(120):
  x=205+int(k*1470/119);spike=sum(v*math.exp(-((k-p)/1.5)**2) for p,v in peaks);y=int(665-4*math.sin(k*.55)-spike);points.append((x,y))
 poly='m '+str(points[0][0])+' '+str(points[0][1])+' '+' '.join(f'l {x} {y}' for x,y in points)+' '+' '.join(f'l {x} {y+5}' for x,y in reversed(points))
 extra.append(f'Dialogue: 2,{tc(start)},{tc(end)},Diagram,,0,0,0,,{{\\an7\\pos(0,0)\\clip(200,400,201,700)\\t(0,1450,0.45,\\clip(200,400,1680,700))\\1c&HD4B606&\\bord0\\p1}}{poly}{{\\p0}}\n')
(P/'video.ass').write_text(base+''.join(events)+''.join(extra),encoding='utf8')
print('subtitles',len(events),'graphics events',len(extra))
