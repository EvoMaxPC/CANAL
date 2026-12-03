from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import os,sys,math,subprocess,textwrap,random
import imageio_ffmpeg
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(P.parent/'motion'));from escenas import E
os.chdir(ROOT);D=P/'frames';D.mkdir(exist_ok=True)
S=3;W,H=3840,2160;PUR='#8B5CF6';CY='#36DEF1';WHITE='#F8FAFF';MUT='#A9BACD';DARK='#080A11';PALE='#D9CCFF';FADED='#5E7790'
fonts={k:str(P.parent/'motion/fonts'/('Inter-'+v+'.ttf')) for k,v in [('r','Regular'),('m','SemiBold'),('b','Bold'),('x','ExtraBold')]}
def ft(sz,k='r'):return ImageFont.truetype(fonts[k],max(1,round(sz*S)))
def T(d,xy,text,sz=20,color=WHITE,k='r',width=None):
 while width and d.textlength(text,font=ft(sz,k))>width*S and sz>10:sz-=1
 d.text((round(xy[0]*S),round(xy[1]*S)),text,font=ft(sz,k),fill=color)
def rect(d,box,fill=None,outline=None,width=1,r=6):d.rounded_rectangle(tuple(round(x*S) for x in box),r*S,fill=fill,outline=outline,width=width*S)
def L(d,points,color=CY,w=2):d.line([(round(x*S),round(y*S)) for x,y in points],fill=color,width=w*S,joint='curve')
def ellipse(d,box,fill=None,outline=None,w=1):d.ellipse(tuple(round(x*S) for x in box),fill=fill,outline=outline,width=w*S)
def img(w,h):return Image.new('RGBA',(round(w*S),round(h*S)),(0,0,0,0))
def save(im,idx,key,x,y,delay=.2,mode='slide'):
 p=D/f'{idx:02}_{key}.png';im.save(p,optimize=True);return(p,round(x*S),round(y*S),float(delay),mode)
def small_glow(w,h,center,r,color):
 a=img(w,h);d=ImageDraw.Draw(a);x,y=center;ellipse(d,(x-r,y-r,x+r,y+r),fill=color);return a.filter(ImageFilter.GaussianBlur(round(r*S*.70)))
# Each image appears only in one shot. New images are fictional concept art, not product/game screenshots.
OVERRIDES={'EL PLANIFICADOR REPARTE TIEMPO':'scheduler.jpg','UN HILO ESENCIAL SATURADO':'bottleneck.jpg','POCA RAM · MENOS MARGEN':'memory.jpg','COMPARTE MEMORIA DEL SISTEMA':'integrated.jpg','CPU · GPU · PANTALLA':'pipeline.jpg','COUNTER-STRIKE 2':'game.jpg','EL PROMEDIO NO CUENTA TODO':'frametime.jpg','LA CAPTURA PUEDE COMPETIR':'capture.jpg','UNA ESCENA REPETIBLE':'benchmark.jpg','ESTABILIZÁ EL EQUIPO':'thermal.jpg'}

def image_path(e):
 if e[3] in OVERRIDES:return P/'assets'/OVERRIDES[e[3]]
 return P.parent/e[5] if e[5] and not e[5].startswith('SCREEN_') else None

def backdrop(i,e):
 st,kind,section,title,items,asset=e
 # Cinematic static composition; all movement is restricted to graphics.
 small=Image.new('RGBA',(1280,720),(7,9,16,255));g=Image.new('RGBA',(1280,720));d=ImageDraw.Draw(g)
 for k in range(8):
  a=16-k*2;d.ellipse((710-70*k,-300-55*k,1550+70*k,540+55*k),outline=(100,60,220,max(0,a)),width=24)
 d.ellipse((720,120,1450,840),fill=(12,78,105,30));g=g.filter(ImageFilter.GaussianBlur(55));small=Image.alpha_composite(small,g)
 source=image_path(e)
 if source:
  pic=ImageOps.fit(Image.open(source).convert('RGB'),(1280,720),Image.Resampling.LANCZOS).convert('RGBA')
  pic=Image.blend(pic,Image.new('RGBA',(1280,720),(5,8,15,255)),.30)
  mask=Image.new('L',(1280,720));mask.putdata([round(255*(.07+.93*min(1,max(0,(x-310)/430)))) for y in range(720) for x in range(1280)])
  small=Image.composite(pic,small,mask)
 # Grid with perspective-inspired diagonals, subdued and different phase per chapter.
 grid=Image.new('RGBA',(1280,720));d=ImageDraw.Draw(grid);phase=(i%5)*16
 if not source and not (asset and asset.startswith('SCREEN_')):
  for x in range(-180+phase,1450,110):d.line((x,150,x+210,620),fill=(85,117,155,28),width=1)
  for y in (210,300,390,480,570):d.line((60,y,1220,y),fill=(99,132,172,22),width=1)
 small=Image.alpha_composite(small,grid).convert('RGB').resize((W,H),Image.Resampling.LANCZOS);d=ImageDraw.Draw(small)
 # Quiet editorial chrome, not a repeating full-frame panel.
 rect(d,(64,31,74,41),CY,None,r=2);T(d,(87,28),section,11,PALE,'b',width=890)
 L(d,[(64,56),(188,56)],PUR,2)
 T(d,(1090,30),f'{i+1:02} / {len(E):02}',10,FADED,'m',width=125)
 if source:T(d,(1000,590),'ARTE CONCEPTUAL',10,MUT,'m',width=210)
 if asset and asset.startswith('SCREEN_'):
  path=P.parent/'motion/capturas'/('modo_juego_windows11.png' if asset=='SCREEN_GAME' else 'graficos_windows11.png')
  s=Image.open(path).convert('RGB');s=s.crop((215,20,695,285) if asset=='SCREEN_GAME' else (350,75,930,550))
  s.thumbnail((510,340));scale=min(510/s.width,340/s.height);s=s.resize((round(s.width*scale*S),round(s.height*scale*S)),Image.Resampling.LANCZOS)
  # Actual screenshot, not generative reconstruction.
  small.paste(s,(round(700*S),round(216*S)));d=ImageDraw.Draw(small)
  T(d,(700,575),'CAPTURA REAL · WINDOWS 11 · INGLÉS',10,WHITE,'m',width=510)
  T(d,(700,593),'FUENTE: '+('THEWINDOWSCLUB.COM' if asset=='SCREEN_GAME' else 'GHACKS.NET'),10,MUT,'m',width=510)
 # Bottom safe area; plain source warning is not a fake performance metric.
 T(d,(64,686),'ARTE CONCEPTUAL · CIFRAS ATRIBUIDAS CUANDO CORRESPONDE',9,FADED,'m',width=970)
 if kind=='number' and title in ('1280 × 960','1920 × 1080','1080p · CALIDAD BAJA','1080p · CALIDAD MEDIA'):
  labels=['1280 × 960','1920 × 1080'] if '×' in title else ['1080p · BAJA','1080p · MEDIA']
  for j,label in enumerate(labels):
   y=[270,403][j];T(d,(413,y-23),label,17,WHITE,'b');rect(d,(413,y+30,935,y+45),'#182839',None,r=5)
  T(d,(414,532),'FUENTE: 9ERZA · CAPFRAMEX · PC DE GAMA ALTA' if '×' in title else 'FUENTE: NOTEBOOKCHECK · RADEON 780M · 2023',11,MUT,'m',width=770)
  T(d,(414,554),'NO MIDE EL EFECTO DE MODO JUEGO',11,PALE,'b',width=750)
 if kind=='graph':
  for y in [280,335,390,445,500]:L(d,[(135,y),(1120,y)],'#28445A',1)
  L(d,[(135,250),(135,500),(1120,500)],'#3E6174',1)
  T(d,(145,518),'FRAMETIME  /  ESQUEMA CONCEPTUAL · NO MEDICIÓN',12,MUT,'m',width=1000)
 path=D/f'{i:02}_bg.jpg';small.save(path,quality=94,subsampling=0);return path

def textblock(text,limit=820,sz=37):
 # The specific headline determines line breaks; preserve max two lines and visual hierarchy.
 words=text.split();measure=ImageDraw.Draw(img(1,1));lines=[];line=''
 for word in words:
  n=(line+' '+word).strip()
  if line and measure.textlength(n,font=ft(sz,'x'))>limit*S:lines.append(line);line=word
  else:line=n
 if line:lines.append(line)
 if len(lines)>2:return textblock(text,limit,sz-2)
 im=img(limit+15,135);d=ImageDraw.Draw(im)
 for j,line in enumerate(lines):T(d,(0,j*(sz+6)),line,sz,WHITE,'x',width=limit)
 return im,len(lines)

def title_layer(i,e):
 kind=e[1];title=e[3]
 if kind=='question':return []
 wide=1080 if kind in ('number','graph','matrix','process','compare','emphasis','end') else 900
 im,_=textblock(title,wide,40 if kind in ('emphasis','end') else 36)
 return [save(im,i,'title',64,78,.16)]

def icon(kind,size=100):
 # Original, generic line iconography; not a simulated application screenshot or logo.
 im=img(100,100);d=ImageDraw.Draw(im);c=CY;w=2
 if kind in ('HILOS','HILO'):
  for n in range(3):
   y=28+n*22;L(d,[(17,y),(83,y)],c,2);rect(d,(25+n*13,y-5,41+n*13,y+5),PUR,None,1,2)
 elif kind in ('GPU','PROCESA','MISMA GPU'):
  rect(d,(20,22,80,78),None,c,2,5)
  for x in (29,45,61):
   for y in (32,48,64):rect(d,(x,y,x+10,y+10),None,PUR,1,1)
 elif kind in ('CPU','TRABAJO','ESPERA','CUADRO TARDÍO','PREPARA'):
  rect(d,(24,24,76,76),None,c,2,5);rect(d,(35,35,65,65),None,PUR,2,2)
  for u in (31,43,55,67):L(d,[(u,14),(u,24)],c,w);L(d,[(u,76),(u,86)],c,w);L(d,[(14,u),(24,u)],c,w);L(d,[(76,u),(86,u)],c,w)
 elif 'RAM' in kind or 'MEMORIA' in kind:
  rect(d,(14,35,86,65),None,c,2,3)
  for u in (23,38,53,68):rect(d,(u,42,u+10,55),None,PUR,1,1)
  for u in range(23,80,9):L(d,[(u,65),(u,72)],c,2)
 elif 'DISCO' in kind or 'SSD' in kind:
  rect(d,(18,21,82,79),None,c,2,8);ellipse(d,(31,30,68,67),None,PUR,2);ellipse(d,(45,45,54,54),CY)
 elif 'CAPTURA' in kind:
  rect(d,(14,26,70,72),None,c,2,6);ellipse(d,(30,37,55,62),None,PUR,2);L(d,[(70,39),(84,30),(84,68),(70,60)],c,2)
 elif 'PANTALLA' in kind or 'MUESTRA' in kind:
  rect(d,(15,22,85,69),None,c,2,5);L(d,[(50,70),(50,82),(35,82),(65,82)],PUR,2)
 else:
  ellipse(d,(18,18,82,82),None,c,2);L(d,[(33,50),(47,64),(69,37)],PUR,3)
 return im if size==100 else im.resize((size*S,size*S),Image.Resampling.LANCZOS)

def dot():
 z=img(38,38);g=small_glow(38,38,(19,19),12,(24,197,230,130));z.alpha_composite(g);d=ImageDraw.Draw(z);ellipse(d,(15,15,23,23),WHITE);ellipse(d,(12,12,26,26),None,CY,1);return z

def visual(i,e):
 start,kind,section,title,items,asset=e;layers=title_layer(i,e)
 if kind=='question':
  # A full-bleed typographic reveal, deliberately separate from subtitle captions.
  lines=['¿PUEDE EMPEORAR','LA EXPERIENCIA?'] if i==0 else ['¿Y CON UNA','GRÁFICA INTEGRADA?']
  for j,text in enumerate(lines):
   im=img(1150,85);d=ImageDraw.Draw(im);T(d,(0,0),text,52,WHITE if j==0 else CY,'x',width=1120)
   layers.append(save(im,i,f'question{j}',75,225+j*70,.25+j*.40))
 elif kind in ('emphasis','end'):
  # Large independent typographic statement and editorial footnote; no card template.
  line=img(1000,90);d=ImageDraw.Draw(line);L(d,[(0,6),(95,6)],CY,3);T(d,(0,25),items[0] if items else 'PROBÁ Y COMPARÁ',21,MUT,'m',width=960)
  layers.append(save(line,i,'statement',66,245,.65))
  if kind=='end':
   for j,it in enumerate(['MEDÍ','COMPARÁ','CONTAME']):
    a=img(270,60);d=ImageDraw.Draw(a);T(d,(0,0),it,24,CY if j==1 else WHITE,'b',width=260);layers.append(save(a,i,f'close{j}',68+j*290,360,.55+j*.35))
 elif kind=='number' and title in ('1280 × 960','1920 × 1080','1080p · CALIDAD BAJA','1080p · CALIDAD MEDIA'):
  # Bars and counters live in timed ASS. Left rail identifies the experiment.
  im=img(300,300);d=ImageDraw.Draw(im);T(d,(0,5),'CS2',49,CY,'x');T(d,(0,82),'FPS PROMEDIO',17,WHITE,'b');T(d,(0,120),'PRUEBA EXTERNA',14,MUT,'m');L(d,[(0,157),(205,157)],PUR,2)
  layers.append(save(im,i,'experiment',65,240,.25))
 elif kind=='number' and title=='DOS AJUSTES CAMBIADOS':
  im=img(710,230);d=ImageDraw.Draw(im);T(d,(0,0),'TESTIMONIO',20,PALE,'b');T(d,(0,58),'MODO JUEGO DESACTIVADO',21,WHITE,'m',width=670);T(d,(0,101),'SIN PREFERENCIA ALTO RENDIMIENTO',18,WHITE,'m',width=670);L(d,[(0,145),(600,145)],PUR,2);T(d,(0,162),'SIN DATOS CRUDOS · NO PRUEBA CAUSALIDAD',14,MUT,'b',width=650)
  layers.append(save(im,i,'report',65,245,.28))
 elif kind=='number':
  im=img(1000,230);d=ImageDraw.Draw(im);T(d,(0,0),'1 %',96,CY,'x');T(d,(330,22),'BAJO',45,WHITE,'x');T(d,(330,106),'Resume los cuadros más lentos',21,MUT,'m');layers.append(save(im,i,'metric',65,235,.22))
 elif kind=='graph':
  # Plot paths are custom vector animations in video.ass; no fabricated axis values.
  pass
 elif kind=='matrix':
  top=img(1130,45);d=ImageDraw.Draw(top);T(d,(238,0),'WINDOWS DECIDE',17,CY,'b');T(d,(772,0),'ALTO RENDIMIENTO',17,PALE,'b');layers.append(save(top,i,'cols',65,210,.28))
  for j,label in enumerate(items):
   col=j%2;row=j//2;im=img(500,104);d=ImageDraw.Draw(im);rect(d,(0,0,490,100),(16,24,39,220),(55,95,122,220),1,9);ellipse(d,(22,29,62,69),None,CY if row else PUR,2);T(d,(80,17),label,20,WHITE,'b',width=390);T(d,(80,56),'MISMO JUEGO · MISMA ESCENA',11,MUT,'m',width=380)
   layers.append(save(im,i,f'mat{j}',80+col*565,270+row*126,.40+j*.42))
 elif kind=='compare':
  # Contrast rather than numbered timeline cards.
  im=img(1130,150);d=ImageDraw.Draw(im);L(d,[(562,0),(562,140)],'#416678',2);T(d,(0,10),items[0],30,CY,'x',width=500);T(d,(630,10),items[1],30,PALE,'x',width=480);T(d,(0,78),'UNA VARIABLE',13,MUT,'m');T(d,(630,78),'OTRA OBSERVACIÓN',13,MUT,'m')
  layers.append(save(im,i,'comparison',65,260,.32))
 elif title=='LAS OPCIONES PUEDEN COINCIDIR':
  # Two alternatives converge, rather than implying one setting causes the other.
  wire=img(1130,300);d=ImageDraw.Draw(wire);L(d,[(190,65),(480,65),(620,145),(875,145)],'#5B92A8',2);L(d,[(190,225),(480,225),(620,145)],'#8569C9',2);layers.append(save(wire,i,'branchlines',70,220,.24))
  for j,(label,x,y) in enumerate([('WINDOWS DECIDE',70,232),('ALTO RENDIMIENTO',70,392),('MISMA GPU',955,312)]):
   n=img(225,125);d=ImageDraw.Draw(n);ellipse(d,(15,8,90,83),(8,17,28,225),CY if j!=1 else PUR,2);n.alpha_composite(icon('GPU' if j==2 else 'OPCIÓN',75),(15*S,8*S));T(d,(0,95),label,15,WHITE,'b',width=220);layers.append(save(n,i,f'branch{j}',x,y,.38+j*.45))
 elif title=='LA CAPTURA PUEDE COMPETIR':
  wire=img(1130,300);d=ImageDraw.Draw(wire)
  for x,y in [(100,45),(100,225),(1000,45),(1000,225)]:L(d,[(565,135),(x,y)],'#416B80',2)
  layers.append(save(wire,i,'spokes',65,220,.24))
  for j,(label,x,y) in enumerate([('CAPTURA',550,300),('CPU',75,210),('GPU',1030,210),('MEMORIA',75,390),('DISCO',1030,390)]):
   n=img(170,120);d=ImageDraw.Draw(n);ellipse(d,(10,5,75,70),(8,17,28,225),CY if j%2==0 else PUR,1);n.alpha_composite(icon(label,65),(10*S,5*S));T(d,(0,78),label,14,WHITE,'b',width=165);layers.append(save(n,i,f'spoke{j}',x,y,.35+j*.38))
 elif kind in ('process','flow'):
  override={'PAGINACIÓN':['RAM','DISCO'],'LA CAPTURA PUEDE COMPETIR':['CAPTURA','CPU','GPU','MEMORIA','DISCO'],'LAS OPCIONES PUEDEN COINCIDIR':['WINDOWS DECIDE','ALTO RENDIMIENTO','MISMA GPU']}
  arr=override.get(title,items)
  if len(arr)>1:
   n=len(arr);gap=950/(n-1);rail=img(1050,70);dr=ImageDraw.Draw(rail);L(dr,[(68,36),(1018,36)],'#284E65',2)
   layers.append(save(rail,i,'rail',65,330,.20));layers.append(save(dot(),i,'spark',65+68-19,330+36-19,.60,'traverse'))
   for j,it in enumerate(arr):
    # Node core and caption are a single small native-4K layer, not a repeated large card.
    x=65+j*gap;node=img(205,180);d=ImageDraw.Draw(node);ellipse(d,(20,8,118,106),(8,17,28,220),'#3B8499',1);node.alpha_composite(icon(it),(19*S,7*S));T(d,(0,126),it,15,WHITE,'b',width=205)
    layers.append(save(node,i,f'node{j}',x,282,.35+j*.38))
  elif items:
   z=img(1020,140);d=ImageDraw.Draw(z);L(d,[(0,10),(60,10)],CY,3);T(d,(0,35),items[0],22,MUT,'m',width=1000);layers.append(save(z,i,'detail',65,260,.36))
 elif kind in ('brands','brand'):
  # Compact animated identifiers and separators replace large repetitive boxed cards.
  arr=items if kind=='brands' else [title]+items
  for j,it in enumerate(arr):
   im=img(580,74);d=ImageDraw.Draw(im);ellipse(d,(1,5,49,53),None,CY if j%2==0 else PUR,2);rect(d,(19,23,31,35),CY if j%2==0 else PUR,None,r=2);T(d,(68,10),it,20,WHITE,'b',width=500);L(d,[(68,56),(440,56)],'#385062',1)
   layers.append(save(im,i,f'brand{j}',65+(j%2)*570,230+(j//2)*100,.28+j*.40))
 elif kind=='screen':
  for j,it in enumerate(items):
   im=img(520,70);d=ImageDraw.Draw(im);T(d,(0,0),f'0{j+1}',14,CY,'b');T(d,(55,0),it,20,WHITE,'m',width=450);L(d,[(55,42),(450,42)],'#3E5A6C',1)
   layers.append(save(im,i,f'screen{j}',66,250+j*82,.40+j*.45))
 else:
  # Deliberately lightweight editorial rows; no filled repeating panels.
  for j,it in enumerate(items):
   im=img(960,75);d=ImageDraw.Draw(im);T(d,(0,1),f'0{j+1}',13,CY if j%2==0 else PALE,'b');L(d,[(42,15),(72,15)],PUR if j%2 else CY,2);T(d,(90,0),it,22,WHITE,'m',width=820);L(d,[(90,43),(700,43)],'#304858',1)
   layers.append(save(im,i,f'row{j}',66,230+j*80,.38+j*.48))
 return layers

def gen():return[(backdrop(i,e),visual(i,e)) for i,e in enumerate(E)]

def render(m):
 ff=imageio_ffmpeg.get_ffmpeg_exe();segs=P/'segments';segs.mkdir(exist_ok=True)
 for i,(bg,layers) in enumerate(m):
  if '--test' in sys.argv and i not in (0,6,9,16,20,21,26,27,29,49,51,52,57):continue
  a=round(E[i][0]*30)/30;b=round((E[i+1][0] if i+1<len(E) else 424.93)*30)/30
  if i==0:a=0
  dur=b-a;dest=segs/f'{i:02}.mp4'
  if dest.exists() and dest.stat().st_size>10000:continue
  cmd=[ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(bg)]
  for path,x,y,delay,mode in layers:cmd+=['-loop','1','-framerate','30','-i',str(path)]
  filters=[];last='0:v'
  for j,(path,x,y,delay,mode) in enumerate(layers):
   filters.append(f'[{j+1}:v]format=rgba,fade=t=in:st={delay:.3f}:d=0.36:alpha=1[fg{j}]')
   ease=f'max(0\\,1-min(max((t-{delay:.3f})/0.55\\,0)\\,1))'
   if mode=='traverse':xexpr=f'{x}+2850*(1-pow(max(0\\,1-min(max((t-{delay:.3f})/{max(1.0,min(dur-1,4)):.2f}\\,0)\\,1))\\,3))'
   else:xexpr=f'{x}-42*pow({ease}\\,3)'
   filters.append(f'[{last}][fg{j}]overlay=x={xexpr}:y={y}:shortest=1[ov{j}]');last=f'ov{j}'
  ass=P/'video.ass';fonts=P.parent/'motion/fonts'
  filters.append(f'[{last}]setpts=PTS+{a:.6f}/TB,ass=\'{ass}\':fontsdir=\'{fonts}\',setpts=PTS-STARTPTS[v]')
  cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-t',f'{dur:.5f}','-an','-c:v','libx264','-preset','superfast','-profile:v','baseline','-tune','stillimage','-crf','28','-threads','2','-pix_fmt','yuv420p','-g','60','-movflags','+faststart',str(dest)]
  print('render',i,round(a,2),round(dur,2),E[i][3],flush=True);subprocess.run(cmd,check=True)
 if '--test' in sys.argv:return
 (P/'segments.txt').write_text(''.join("file '"+str((segs/f'{i:02}.mp4').resolve())+"'\n" for i in range(len(m))))
 out=ROOT/'produccion/final/Modo_Juego_AAA_Motion.mp4';source=ROOT/'produccion/final/Modo_Juego_Motion_Premium.mp4'
 subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(P/'segments.txt'),'-i',str(source),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','-shortest',str(out)],check=True)
 print('DONE',out,os.path.getsize(out),flush=True)
if __name__=='__main__':
 visual_images=[image_path(e) for e in E if image_path(e)];assert len(visual_images)==len(set(visual_images)), 'image repeated'
 manifest=gen();print('shots',len(manifest),'unique photos',len(visual_images),flush=True)
 if '--frames' not in sys.argv:render(manifest)
