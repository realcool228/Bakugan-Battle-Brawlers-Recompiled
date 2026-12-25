"""Spatial filter for captured BGR frames. Run once per source frame."""
VERTEX = """#version 330
out vec2 uv;
void main(){
 vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 uv=v;gl_Position=vec4(2.*v-1.,0.,1.);
}"""
FRAGMENT = """#version 330
uniform sampler2D src;
uniform float strength;
in vec2 uv;out vec4 color;
float lum(vec3 c){return dot(c,vec3(.0722,.7152,.2126));}
uniform sampler2D history,velocity;
uniform bool reuse;
float stripes(vec2 dir){
 float lo=1.,hi=0.,total=0.,first=0.,last=0.,largest=0.;
 for(int i=-4;i<=4;i++){
  float v=lum(textureLod(src,uv+float(i)*dir,0.).rgb);
  if(i==-4)first=v;
  else{float m=abs(v-last);total+=m;largest=max(largest,m);}
  hi=max(hi,v);lo=min(lo,v);last=v;
 }
 float span=hi-lo;
 // A single outline gives at most two transitions. Repeated stripes give more.
 return smoothstep(.018,.075,span)*smoothstep(1.45,2.55,(total-.35*abs(first-last))/(span+.002))
        *(1.-smoothstep(.26,.65,largest));
}
void main(){
 vec3 c=texture(src,uv).rgb;
 vec3 n=textureOffset(src,uv,ivec2(0,1)).rgb;
 vec3 s=textureOffset(src,uv,ivec2(0,-1)).rgb;
 vec3 e=textureOffset(src,uv,ivec2(1,0)).rgb;
 vec3 w=textureOffset(src,uv,ivec2(-1,0)).rgb;
 vec3 ne=textureOffset(src,uv,ivec2(1,1)).rgb;
 vec3 sw=textureOffset(src,uv,ivec2(-1,-1)).rgb;
 vec3 nw=textureOffset(src,uv,ivec2(-1,1)).rgb;
 vec3 se=textureOffset(src,uv,ivec2(1,-1)).rgb;
 vec3 lo=min(min(n,s),min(e,w)),hi=max(max(n,s),max(e,w));
 vec3 avg=(n+s+e+w-lo-hi)*.5;
 vec3 dl=min(min(ne,sw),min(nw,se)),dh=max(max(ne,sw),max(nw,se));
 vec3 diag=(ne+sw+nw+se-dl-dh)*.5;
 vec3 ref=mix(avg,diag,.36);
 float y=lum(c);
 vec4 d=abs(vec4(lum(n),lum(e),lum(ne),lum(nw))-y);
 vec4 b=abs(vec4(lum(s),lum(w),lum(sw),lum(se))-y);
 vec4 pair=max(d,b);
 float line=min(min(pair.x,pair.y),min(pair.z,pair.w));
 float edge=abs(lum(avg)-lum(diag));
 float err=abs(y-lum(ref));
 float isolated=smoothstep(.018,.12,line)*(1.-smoothstep(.055,.27,edge));
 float noise=smoothstep(.016,.095,err)*(1.-smoothstep(.1,.38,lum(hi-lo)));
 float amount=max(isolated,noise*.55*smoothstep(.008,.045,line));
 vec3 base=mix(c,ref,strength*amount);
 if(strength>.95){
  vec2 px=1./vec2(textureSize(src,0));
  float vertical=stripes(vec2(0,px.y*2.65));
  float horizontal=stripes(vec2(px.x*2.65,0));
  float mask=max(vertical,horizontal);
  vec3 wide=textureLod(src,uv,2.45).rgb;
  vec3 fine=textureLod(src,uv,1.3).rgb;
  vec3 smoothColor=mix(fine,wide,.65);
  float limit=1.-smoothstep(.18,.42,length(base-smoothColor));
  float blend=mask*limit;
  base=mix(base,smoothColor,.86*blend);
  if(reuse && blend>.01){
   vec2 mv=texture(velocity,uv).rg;
   vec2 old=uv-mv;
   vec3 past=textureLod(history,old,0.).rgb;
   float valid=(1.-smoothstep(.04,.21,length(past-smoothColor)))*(1.-smoothstep(.012,.065,length(mv)));
   base=mix(base,clamp(past,smoothColor-.065,smoothColor+.065),.56*blend*valid);
  }
 }
 color=vec4(base,1.);

}"""
class Clean:
 def __init__(self,ctx,strength):
  self.ctx=ctx
  self.program=ctx.program(vertex_shader=VERTEX,fragment_shader=FRAGMENT)
  self.program['strength']=strength
  self.vao=ctx.vertex_array(self.program,[])
  self.arena=strength>.95
  self.program['history']=1;self.program['velocity']=2
  self.src=None
 def apply(self,data,target,prev=None,flow=None):
  if not self.src or self.src.size!=target.size:
   if self.src:self.src.release()
   self.src=self.ctx.texture(target.size,4)
   self.src.repeat_x=self.src.repeat_y=False
  self.src.write(data);self.src.use(0)
  if self.arena:self.src.build_mipmaps(0,3)
  self.program['reuse']=prev is not None and flow is not None
  (prev if prev is not None else self.src).use(1)
  (flow if flow is not None else self.src).use(2)
  fb=self.ctx.framebuffer([target])
  screen=self.ctx.fbo or self.ctx.screen
  old=self.ctx.viewport
  try:
   fb.use();self.vao.render(vertices=3)
  finally:
   screen.use();self.ctx.viewport=old;fb.release()

