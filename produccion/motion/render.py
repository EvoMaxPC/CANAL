from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import math,sys,os,subprocess
from escenas import E
import imageio_ffmpeg
P=Path(__file__).resolve().parent; ROOT=P.parent.parent; os.chdir(ROOT)
D=P/'frames';D.mkdir(exist_ok=True);S=3; W=3840;H=2160
BG='#0A0A0F'; PUR='#8B5CF6';CY='#06B6D4';WH='#FFFFFF'; MUT='#B7C7D5';PUR2='#C9AEFF'
fonts={'regular':str(P/'fonts/Inter-Regular.ttf'),'medium':str(P/'fonts/Inter-SemiBold.ttf'),'bold':str(P/'fonts/Inter-Bold.ttf'),'extra':str(P/'fonts/Inter-ExtraBold.ttf')}
def font(sz,weight='regular'):return ImageFont.truetype(fonts[weight],int(sz*S))
def txt(d,xy,text,sz,col=WH,weight='regular',maxw=None):
 while maxw and d.textlength(text,font=font(sz,weight))>maxw*S and sz>9:sz-=1
 d.text((round(xy[0]*S),round(xy[1]*S)),text,font=font(sz,weight),fill=col)
def rr(d,box,fill,outline=None,width=1,r=12):d.rounded_rectangle(tuple(int(i*S) for i in box),r*S,fill=fill,outline=outline,width=width*S)
def size(size):return tuple(int(a*S) for a in size)
def rgba(w,h):return Image.new('RGBA',size((w,h)),(0,0,0,0))
def save_layer(img,idx,name,x,y,delay=.35):
 path=D/f'{idx:02}_{name}.png';img.save(path,optimize=True);return (path,int(x*S),int(y*S),delay)
def circle_badge(label,w=220,h=150):
 im=rgba(w,h);glow=rgba(w,h);g=ImageDraw.Draw(glow);g.ellipse((35*S,8*S,105*S,78*S),fill=(139,92,246,110));glow=glow.filter(ImageFilter.GaussianBlur(13*S));im.alpha_composite(glow)
 d=ImageDraw.Draw(im);d.ellipse((40*S,13*S,100*S,73*S),fill=(26,22,49,245),outline=PUR,width=2*S)
 # Deliberately generic initials, not a reproduction of a trademark.
 short=''.join(x[0] for x in label.split() if x)[:2].upper();ft=font(18,'bold');box=d.textbbox((0,0),short,font=ft);d.text(((70*S-(box[2]-box[0])/2),(43*S-(box[3]-box[1])/2-box[1])),short,font=ft,fill=WH)
 txt(d,(0,91),label,14,WH,'bold',maxw=w-5);return im

def backdrop(idx,entry):
 t,kind,section,title,items,asset=entry
 # Background gradients and image treatments never move or zoom.
 small=Image.new('RGB',(1280,720),BG);glow=Image.new('RGBA',(1280,720));g=ImageDraw.Draw(glow)
 g.ellipse((720,-250,1580,550),fill=(75,35,160,48));g.ellipse((750,350,1450,950),fill=(0,170,200,30));glow=glow.filter(ImageFilter.GaussianBlur(140));small=Image.alpha_composite(small.convert('RGBA'),glow)
 screen=asset and asset.startswith('SCREEN_')
 if asset and not screen:
  img=ImageOps.fit(Image.open(P.parent/asset).convert('RGB'),(1280,720),Image.Resampling.LANCZOS).convert('RGBA');img=Image.blend(img,Image.new('RGBA',(1280,720),(10,10,15,255)),.47)
  grad=Image.new('L',(1280,720));grad.putdata([int(255*(.05+.95*min(1,max(0,(x-440)/410)))) for y in range(720) for x in range(1280)])
  small=Image.composite(img,small,grad)
 if screen:
  source=P/('capturas/modo_juego_windows11.png' if asset=='SCREEN_GAME' else 'capturas/graficos_windows11.png')
  shot=Image.open(source).convert('RGB')
  shot=shot.crop((215,20,695,285) if asset=='SCREEN_GAME' else (350,75,930,550));shot.thumbnail((510,345));k=min(510/shot.width,345/shot.height);shot=shot.resize((int(shot.width*k),int(shot.height*k)),Image.Resampling.LANCZOS)
  small.paste(shot,(700,205));d=ImageDraw.Draw(small);f=ImageFont.truetype(fonts['medium'],11);d.text((700,565),'CAPTURA REAL · WINDOWS 11 · IDIOMA Y VERSIÓN PUEDEN VARIAR',font=f,fill='#CCD2DC');d.text((700,585),'FUENTE: THEWINDOWSCLUB.COM' if asset=='SCREEN_GAME' else 'FUENTE: GHACKS.NET',font=f,fill='#CCD2DC')
 small=small.convert('RGB').resize((W,H),Image.Resampling.LANCZOS);d=ImageDraw.Draw(small)
 d.line([(65*S,28*S),(1215*S,28*S)],fill=PUR,width=2*S)
 d.line([(65*S,667*S),(1215*S,667*S)],fill='#263447',width=S)
 txt(d,(65,36),section,12,PUR2,'bold',maxw=1100)
 txt(d,(65,685),'IMÁGENES CONCEPTUALES, SALVO CAPTURAS ATRIBUIDAS',9,'#A2ACBD','medium',maxw=1000)
 if kind=='number':
  if title in ('1920 × 1080','1080p · CALIDAD MEDIA'):d.line([(715*S,235*S),(715*S,505*S)],fill=CY,width=2*S)
  rr(d,(750,235,1205,505),'#101023','#533D86',1,20);txt(d,(780,455),'ANIMACIÓN DEL DATO · FUENTE EXTERNA' if title!='DOS AJUSTES CAMBIADOS' else 'TESTIMONIO · SIN DATOS CRUDOS',10,MUT,'medium')
 if kind=='graph':
  rr(d,(700,235,1190,485),'#101426','#343B68',1,15)
  for j in range(4):d.line(((710*S,(270+j*55)*S),(1180*S,(270+j*55)*S)),fill='#253851',width=2*S)
  txt(d,(715,460),'FRAMETIME / ms  ·  ILUSTRATIVO',10,MUT,'medium')
 path=D/f'{idx:02}_bg.jpg';small.save(path,quality=88,subsampling=0);return path

def label_layer(text,sub=None):
 im=rgba(1120,110);d=ImageDraw.Draw(im);txt(d,(0,0),text,37,WH,'extra',maxw=1120)
 if sub:txt(d,(0,65),sub,15,MUT,'medium',maxw=1100)
 return im

def item_layer(text,num,width=550):
 im=rgba(width,68);d=ImageDraw.Draw(im);rr(d,(0,0,width-4,63),(19,20,38,228),(105,93,155,170),1,10);rr(d,(0,0,4,63),CY if num%2==0 else PUR,None,1,2)
 txt(d,(21,14),text,19,WH,'medium',maxw=width-46);return im

def timeline_layer(text,num,width=268):
 im=rgba(width,140);d=ImageDraw.Draw(im);rr(d,(0,0,width-5,132),(19,20,38,225),(95,78,151,210),1,12)
 d.ellipse((17*S,18*S,53*S,54*S),fill=PUR if num%2 else CY);txt(d,(28,19),str(num+1),14,'#FFFFFF','bold');txt(d,(18,74),text,15,WH,'bold',maxw=width-35);return im

def layers(idx,entry):
 start,kind,section,title,items,asset=entry;out=[]
 if kind=='question':
  # Staggered phrase groups: a restrained typewriter treatment, no camera motion.
  words=title.split();rows=[words[:max(2,len(words)//2)],words[max(2,len(words)//2):]];delay=.3
  for line,ws in enumerate(rows):
   sizes=[]
   for word in ws:
    im=rgba(550,95);d=ImageDraw.Draw(im);txt(d,(0,0),word,42,WH,'extra');bb=d.textbbox((0,0),word,font=font(42,'extra'));width=(bb[2]-bb[0])/S;im=im.crop((0,0,int((width+12)*S),95*S));sizes.append((im,width))
   full=sum(w+13 for _,w in sizes)-13;x=(1280-full)/2
   for im,width in sizes:out.append(save_layer(im,idx,f'q{line}_{round(x)}',x,245+line*70,delay));x+=width+13;delay+=.22
 elif kind in ('emphasis','end'):
  im=rgba(1130,190);d=ImageDraw.Draw(im);rr(d,(0,0,1120,175),(20,18,39,220),(139,92,246,200),1,18);txt(d,(32,28),title,40,WH,'extra',maxw=1055)
  if items:txt(d,(33,108),items[0],20,MUT,'medium',maxw=1045)
  out.append(save_layer(im,idx,'hero',74,226,.23))
 elif kind=='number':
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  for j,it in enumerate(items):out.append(save_layer(item_layer(it,j,570),idx,f'item{j}',65,230+j*90,.48+j*.5))
 elif kind=='graph':
  out.append(save_layer(label_layer(title),idx,'title',65,75,.20))
  for j,it in enumerate(items):out.append(save_layer(item_layer(it,j,565),idx,f'item{j}',65,240+j*90,.55+j*.6))
 elif kind in ('brand','brands'):
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  # Generic circular badges with clear labels; never counterfeit corporate marks.
  if kind=='brand':
   out.append(save_layer(circle_badge(title,260),idx,'badge',75,225,.40))
   for j,it in enumerate(items):out.append(save_layer(item_layer(it,j,555),idx,f'item{j}',345,240+j*90,.8+j*.5))
  else:
   for j,it in enumerate(items):
    x=65+(j%2)*280;y=220+(j//2)*155
    out.append(save_layer(circle_badge(it,270),idx,f'badge{j}',x,y,.35+j*.5))
 elif kind in ('process','flow'):
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  if len(items)==1:
   out.append(save_layer(item_layer(items[0],0,850),idx,'item0',65,270,.5))
  else:
   n=len(items);w=min(268,int(1120/n));gap=(1120-n*w)/max(1,n-1)
   rail=rgba(1120,12);dr=ImageDraw.Draw(rail);dr.rounded_rectangle((0,3*S,1115*S,8*S),radius=2*S,fill=(6,182,212,190));out.append(save_layer(rail,idx,'rail',65,400,.25))
   for j,it in enumerate(items):out.append(save_layer(timeline_layer(it,j,w),idx,f'step{j}',65+j*(w+gap),250,.42+j*.55))
 elif kind=='matrix':
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  for j,it in enumerate(items):
   x=65+(j%2)*565;y=215+(j//2)*105
   out.append(save_layer(item_layer(it,j,540),idx,f'cell{j}',x,y,.4+j*.48))
 elif kind=='compare':
  divider=rgba(24,195);d=ImageDraw.Draw(divider);d.rounded_rectangle((10*S,8*S,14*S,180*S),radius=2*S,fill=CY);out.append(save_layer(divider,idx,'divider',628,220,.25))
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  for j,it in enumerate(items):out.append(save_layer(timeline_layer(it,j,480),idx,f'compare{j}',75+j*600,250,.40+j*.65))
 elif kind=='screen':
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  for j,it in enumerate(items):out.append(save_layer(item_layer(it,j,555),idx,f'item{j}',65,245+j*95,.55+j*.65))
 else:
  out.append(save_layer(label_layer(title),idx,'title',65,75,.18))
  for j,it in enumerate(items):out.append(save_layer(item_layer(it,j,580),idx,f'item{j}',65,210+j*80,.45+j*.52))
 return out

def gen():
 return [(backdrop(i,e),layers(i,e)) for i,e in enumerate(E)]
def render(manifest):
 ff=imageio_ffmpeg.get_ffmpeg_exe();segs=P/'segments';segs.mkdir(exist_ok=True)
 for i,(bg,lay) in enumerate(manifest):
  if '--test' in sys.argv and i not in (0,6,20,26,29,52,56):continue
  a=round(E[i][0]*30)/30;b=round((E[i+1][0] if i+1<len(E) else 424.93)*30)/30;dur=b-a
  if i==0:a=0;dur=b
  dest=segs/f'{i:02}.mp4'
  if dest.exists() and dest.stat().st_size>10000:continue
  cmd=[ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(bg)]
  for path,x,y,delay in lay:cmd+=['-loop','1','-framerate','30','-i',str(path)]
  filters=[];last='0:v'
  for j,(path,x,y,delay) in enumerate(lay):
   fade=.18 if E[i][1]=='question' else .34
   filters.append(f'[{j+1}:v]format=rgba,fade=t=in:st={delay:.3f}:d={fade}:alpha=1[fg{j}]')
   # A short ease-out movement affects only the graphic, never the camera.
   ease=f'{x}-54*pow(max(0\\,1-min(max((t-{delay:.3f})/0.55\\,0)\\,1))\\,3)'
   filters.append(f'[{last}][fg{j}]overlay=x={ease}:y={y}:shortest=1[ov{j}]');last=f'ov{j}'
  ass=P/'video.ass';filters.append(f'[{last}]setpts=PTS+{a:.6f}/TB,ass=\'{ass}\':fontsdir=\'{P}/fonts\',setpts=PTS-STARTPTS[v]')
  cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-t',f'{dur:.5f}','-an','-c:v','libx264','-preset','superfast','-profile:v','baseline','-tune','stillimage','-crf','30','-threads','2','-pix_fmt','yuv420p','-g','60','-movflags','+faststart',str(dest)]
  print('render',i,round(a,2),round(dur,2),E[i][1],flush=True);subprocess.run(cmd,check=True)
 if '--test' in sys.argv:return
 (P/'segments.txt').write_text(''.join("file '"+str((segs/f'{i:02}.mp4').resolve())+"'\n" for i in range(len(manifest))))
 out=ROOT/'produccion/final/Modo_Juego_Motion_Premium.mp4';source=ROOT/'produccion/final/Modo_Juego_Tipografia.mp4'
 # Retain original narration/music and add synthesized, quiet transitions.
 subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(P/'segments.txt'),'-i',str(source),'-i',str(P/'sfx.wav'),'-filter_complex','[1:a][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-19:TP=-1.2:LRA=11[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','-shortest',str(out)],check=True)
 print('DONE',out,os.path.getsize(out),flush=True)
if __name__=='__main__':
 m=gen();print('scenes',len(m),'unique visual assets',len({e[5] for e in E if e[5]}),flush=True)
 if '--frames' not in sys.argv:render(m)
