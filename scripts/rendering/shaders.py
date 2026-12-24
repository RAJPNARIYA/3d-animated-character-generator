"""GLSL from the Dino Buddy and College Boy films: wrap lighting, soft shadows, wind-blown grass, depth blur."""
COMMON = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
'''
MV = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
in vec3 p,n,c;in vec2 uv;in float k;out vec3 P,N,C;out vec2 U;flat out float K;void main(){P=p;N=n;C=c;U=uv;K=k;gl_Position=VP*vec4(p,1);}'''
MF = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
in vec3 P,N,C;in vec2 U;flat in float K;out vec4 o;uniform sampler2D tex;uniform float farlight;
void main(){vec3 n=normalize(N),v=normalize(eye-P);if(dot(n,v)<0.&&K>2.5&&K<3.5)n=-n;
 vec3 a=L(K>.5&&K<2.5?texture(tex,U).rgb:C);
 if(K>3.5&&K<4.5){o=fin(vec3(1.05),P);return;}
 if(K>4.5){o=vec4(pow(mix(a*.80+vec3(.02,.05,.10),a,smoothstep(-.6,.7,n.z+n.y*-.3)),vec3(1/2.2)),1.);return;}
 float d=dot(n,sun);float s=farlight>.5?1.:shadow(P+n*.012);float w=smoothstep(-.35,1.,d);w*=mix(.42,1.,mix(1.,s,smoothstep(-.1,.25,d)));
 vec3 sky=mix(vec3(.23,.34,.16),vec3(.50,.62,.80),n.z*.5+.5);
 vec3 c=a*(w*vec3(1.02,.94,.80)*1.0+sky*.62);
 c+=a*vec3(.35,.10,.02)*.35*exp(-pow((d+.05)*4.,2.))*(K<1.5?1.:0.);
 float f=pow(1.-max(dot(n,v),0.),3.);c+=vec3(.75,.88,1.)*f*.20*(n.z*.4+.6)*(K<2.5?1.:0.)*(farlight>.5?.3:1.);
 vec3 h=normalize(sun+v);c+=vec3(1)*pow(max(dot(n,h),0.),K>1.5&&K<2.5?90.:14.)*(K>1.5&&K<2.5?.35:.05)*s;
 if(K>2.5)c=a*(.75+.35*s);
 o=fin(fog(c,P),P);}'''
GV = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
in vec2 v;in vec4 b;in vec3 h;out vec3 P;out vec3 C;
void main(){float T=v.y;vec3 r=vec3(b.xy,0);float H=b.z;vec2 d=b.xy-ctr.xy;float q=length(d);float pr=exp(-q*q/.075)*clamp(1.-ctr.z*3.,0.,1.);
 H*=1.-.55*pr;vec2 dir=vec2(cos(b.w),sin(b.w));float wind=.5+.5*sin(t*1.9-b.x*1.6+b.y*.7)+.25*sin(t*4.3+b.w*3.);
 vec2 bend=dir*.35+vec2(.42,.10)*wind+(q>1e-3?d/q:vec2(0))*pr*1.6;
 vec3 side=normalize(cross(vec3(0,0,1),eye-r));P=r+vec3(bend*H*T*T*.8,H*T*(1.-.12*T))+side*v.x*h.y*(1.-T*.92);
 float sh=mix(.50,1.,shadow(r+vec3(0,0,H*T*.7)))*mix(contact(r),1.,T*.5);
 vec3 lo=vec3(.05,.20,.045),hi=mix(vec3(.26,.58,.10),vec3(.46,.70,.13),h.x);hi=mix(hi,vec3(.62,.78,.22),h.z*.5);
 C=mix(lo,hi,pow(T,.8)*.85+.12)*sh*(1.+.10*wind*T);gl_Position=VP*vec4(P,1);}'''
GF = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
in vec3 P,C;out vec4 o;void main(){o=fin(fog(C,P),P);}'''
FV = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
in vec2 v;out vec3 P;void main(){P=vec3(v,0);gl_Position=VP*vec4(P,1);}'''
FF = '''#version 430
uniform mat4 VP,LVP; uniform vec3 eye,sun,ctr; uniform float t,focus,rng; uniform sampler2DShadow shm;
vec3 L(vec3 c){return pow(c,vec3(2.2));}
float shadow(vec3 p){vec4 q=LVP*vec4(p,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1))))return 1.;
 float a=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(shm,vec3(s.xy+vec2(i,j)*1.5/1024.,s.z-.004));return a/9.;}
float contact(vec3 p){vec2 d=(p.xy-ctr.xy)/vec2(.34,.32);return 1.-.50*exp(-dot(d,d)*1.3)*clamp(1.-ctr.z*2.2,0.,1.);}
float coc(vec3 p){float d=distance(p,eye);return clamp((d-focus-.5-rng*.6)/7.,0.,1.)+clamp((focus-.7-rng*.6-d)/2.2,0.,.5);}
vec3 fog(vec3 c,vec3 p){float d=distance(p,eye);return mix(c,vec3(.60,.80,.93),1.-exp(-max(d-focus-6.,0.)*.018));}
vec4 fin(vec3 c,vec3 p){c=c*1.02;c=mix(c,c/(c+.55)*1.5,smoothstep(.55,1.5,max(c.r,max(c.g,c.b))));return vec4(pow(clamp(c,0.,1.),vec3(1/2.2)),coc(p));}
in vec3 P;out vec4 o;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
float N2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){float n=N2(P.xy*.9)*.6+N2(P.xy*3.1)*.4;float far=smoothstep(3.,9.,distance(P,eye));
 vec3 c=mix(vec3(.075,.27,.05),mix(vec3(.24,.52,.10),vec3(.36,.62,.13),n),max(far,.12+.1*n));c*=mix(.5,1.,shadow(P))*contact(P);o=fin(fog(c,P),P);}'''
SV = '''#version 430
in vec2 v;out vec2 q;void main(){q=v;gl_Position=vec4(v,.99999,1);}'''
SF = '''#version 430
in vec2 q;out vec4 o;uniform mat4 IVP;uniform vec3 eye,sun;void main(){vec4 a=IVP*vec4(q,1,1);vec3 d=normalize(a.xyz/a.w-eye);
 float h=clamp(d.z*2.2,0.,1.);vec3 c=mix(vec3(.80,.94,.98),vec3(.36,.70,.95),pow(h,.7));c+=vec3(1.,.85,.55)*.30*exp(-dot(d.xz-vec2(-.42,.30),d.xz-vec2(-.42,.30))*9.);o=vec4(min(c,1.),1.);}'''
ZV = '''#version 430
uniform mat4 LVP;in vec3 p;void main(){gl_Position=LVP*vec4(p,1);}'''
ZF = '''#version 430
void main(){}'''
