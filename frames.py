"""Window-only frame interpolation. No game memory or clock changes."""
import ctypes as c,sys,time,threading,os,json
from pathlib import Path
base=Path(os.environ['LOCALAPPDATA'])/'BB-Arena'

import numpy as np, cv2, glfw, moderngl as gl
from windows_capture import WindowsCapture
u=c.windll.user32
u.SetProcessDPIAware()
cv2.setNumThreads(2)
clock=time.perf_counter
def rect(h):
 r=(c.c_long*4)();u.GetClientRect(h,r);u.ClientToScreen(h,r)
 return tuple(r)
def run(h,rate,sharp,duration=0,clean=0):
 assert h and u.IsWindow(h)
 assert glfw.init()
 for k in (glfw.DECORATED,glfw.FOCUSED,glfw.FOCUS_ON_SHOW,glfw.VISIBLE):glfw.window_hint(k,0)
 glfw.window_hint(glfw.MOUSE_PASSTHROUGH,1)
 win=glfw.create_window(640,360,'Bakugan • Интерполяция',None,None)
 glfw.make_context_current(win);glfw.swap_interval(0)
 hw=glfw.get_win32_window(win)
 u.SetWindowLongW(hw,-20,u.GetWindowLongW(hw,-20)|0x080000a0)
 ctx=gl.create_context()
 from render_filter import Clean
 cleaner=Clean(ctx,clean) if clean else None
 prog=ctx.program(vertex_shader="""#version 330
 out vec2 uv;
 void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=vec2(v.x,1.-v.y);gl_Position=vec4(2.*v-1.,0.,1.);}
 """,fragment_shader="""#version 330
 uniform sampler2D prev,cur,motion;
 uniform float t,sharp;
 in vec2 uv;out vec4 color;
 void main(){
 vec2 d=texture(motion,uv).rg;
 vec2 p=uv-d*t,q=uv+d*(1.-t);
 vec3 a=texture(prev,p).bgr,b=texture(cur,q).bgr;
 vec3 e=abs(a-b);
 float bad=smoothstep(.15,.55,max(e.r,max(e.g,e.b)));
 float m=mix(t,step(.5,t),bad);
 vec3 rgb=mix(a,b,m);
 if(sharp>0.){
 vec3 blur=mix(textureLod(prev,p,1.).bgr,textureLod(cur,q,1.).bgr,m);
 vec3 detail=rgb-blur;
 float gain=sharp*(1.-smoothstep(.06,.22,length(detail)));
 rgb+=gain*clamp(detail,vec3(-.055),vec3(.055));}
 color=vec4(rgb,1.);}
 """)
 vao=ctx.vertex_array(prog,[])
 for i,k in enumerate(('prev','cur','motion')):prog[k]=i
 prog['sharp']=sharp
 flow=ctx.texture((320,180),2,dtype='f4');flow.repeat_x=flow.repeat_y=False
 dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
 latest=[];lastgray=None;held=False;bypass=False;last_seen=0.
 cap=WindowsCapture(window_hwnd=h,cursor_capture=False,draw_border=False)
 @cap.event
 def on_frame_arrived(frame,capture_control):
  nonlocal lastgray,last_seen
  if u.GetForegroundWindow()!=h:return
  x,y,w,ht=rect(h)
  a=frame.frame_buffer
  if w<100 or ht<100 or frame.height<ht or frame.width<w:return
  l=(frame.width-w)//2;top=max(0,frame.height-ht-l)
  a=a[top:top+ht,l:l+w]
  gray=cv2.cvtColor(cv2.resize(a,(320,180)),cv2.COLOR_BGRA2GRAY)
  last_seen=clock()
  if lastgray is not None and np.array_equal(lastgray,gray):return
  if not gray.any():
   lastgray=None;latest.clear();return
  delta=np.zeros((180,320,2),np.float32)
  cut=lastgray is None or cv2.mean(cv2.absdiff(gray,lastgray))[0]>=32
  if not cut:
   delta=dis.calc(lastgray,gray,None)
   delta[:,:,0]*=1/320;delta[:,:,1]*=1/180
  lastgray=gray
  latest[:]=[(clock(),a.copy(),delta,cut)]
 @cap.event
 def on_closed():pass
 control=cap.start_free_threaded()
 c.windll.winmm.timeBeginPeriod(1)
 start=due=stamp=clock();geom=None;tex=[];mark=0;count=source=mid=0;period=1/30;intervals=[]
 try:
  while u.IsWindow(h) and not glfw.window_should_close(win) and (not duration or clock()-start<duration):
   glfw.poll_events()
   pressed=u.GetForegroundWindow()==h and bool(u.GetAsyncKeyState(0x77)&0x8000)
   if pressed and not held:
    bypass=not bypass
    (base/'frames.json').write_text(json.dumps(dict(output=0,bypass=bypass)))
   held=pressed
   snapshot=latest[:]
   if bypass or u.GetForegroundWindow()!=h or not snapshot or clock()-last_seen>.4 or u.IsIconic(h):
    if geom:glfw.hide_window(win);geom=None;mark=0
    time.sleep(.015);due=stamp=clock();count=source=mid=0;continue
   x,y,w,ht=rect(h)
   if (x,y,w,ht)!=geom:
    geom=x,y,w,ht
    if not u.SetWindowPos(hw,c.c_void_p(-1),x,y,w,ht,0x0050):raise RuntimeError("SetWindowPos failed")
    ctx.viewport=(0,0,w,ht)
   ts,a,d,cut=snapshot[0]
   if rate==0 and ts==mark:
    time.sleep(.002);continue
   if ts!=mark:
    size=(a.shape[1],a.shape[0])
    if not mark or not tex or tex[0].size!=size:
     for o in tex:o.release()
     tex=[ctx.texture(size,4,a) for _ in range(2)]
     for o in tex:
      o.repeat_x=o.repeat_y=False
      if sharp:o.build_mipmaps(0,1)
    tex.reverse()
    flow.write(d)
    if cleaner:cleaner.apply(a,tex[1],tex[0] if not cut and mark and ts-mark<.095 else None,flow)
    else:tex[1].write(a)
    if sharp:tex[1].build_mipmaps(0,1)
    for i,o in enumerate([*tex,flow]):o.use(i)
    gap=ts-mark
    if .012<gap<.085:
     intervals.append(gap);intervals=intervals[-12:]
     period=max(1/60,min(1/20,sum(intervals)/len(intervals)))
    elif gap>=.085:
     intervals.clear();period=1/30
    mark=ts;source+=1
   t=1. if rate==0 or cut else min(1.,max(0.,(clock()-mark)/period+.04))
   prog['t']=t;vao.render(vertices=3);glfw.swap_buffers(win)
   count+=1;mid+=int(0<t<1)
   now=clock()
   if now-stamp>=1:
    stats=dict(bypass=False,native=rate==0,input=round(source/(now-stamp),1),output=round(count/(now-stamp),1),intermediate=mid)
    if duration:print(stats,flush=True)
    (base/'frames.json').write_text(json.dumps(stats))
    stamp=now;count=source=mid=0
   if rate==0:continue
   due=max(due+1/rate,now)
   delay=due-clock()
   if delay>.001:time.sleep(delay-.00065)
   while clock()<due:pass
 finally:
  control.stop();glfw.terminate();c.windll.winmm.timeEndPeriod(1)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 0,float(sys.argv[5]) if len(sys.argv)>5 else 0)



