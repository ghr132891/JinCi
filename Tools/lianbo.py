"""Analytic reflection and contact ripples at the two posts of the canal gate.
P is the sheet position in court cm, 0.75 cm above the opaque pond.
"""
wave="""
float width=max(length(ddx(P.xy)),length(ddy(P.xy)));
float breeze=.87+.15*sin(.0041*P.x-.0028*P.y-Sec*.37)+.12*sin(.007*P.y+Sec*.16);
float2 swell=Wide.yx+float2(.21,-.21)*Wide.xy;
float2 wind=float2(Fine.x-Fine.y,Fine.x+Fine.y)*.707107;
float2 cap=Micro.xy+float2(.42,-.42)*Micro.yx;
float2 slope=(.30*swell+(.148-.093*smoothstep(3.,28.,width))*wind)*breeze;
slope+=.092*(1.-smoothstep(.6,3.6,width))*cap;
return float3(slope,width);
"""

# The nearest intersected surface wins, including side views. No view-aligned
# billboard or duplicate actor is used. Limit the ray to the visible part.
def intersect(center,half,hit):
    return """
{
    float3 c=float3(%s);
    float3 h=float3(%s);
    float3 delta=(c-q)*invDir;
    float3 ext=h*abs(invDir);
    float3 lo=delta-ext,hi=delta+ext;
    float a=max(0.,max(lo.x,max(lo.y,lo.z)));
    float b=min(hi.x,min(hi.y,hi.z));
    if (b>a && a<nearest)
    {
        nearest=a;
        %s
    }
}
"""%(','.join(map(str,center)),','.join(map(str,half)),hit)


def cluster(center,half):
    # Conservative slab test against the same direction and maximum
    # reflection distance as the fine boxes. Skip a whole side at once.
    return """
{
    float3 centerT=(float3(%s)-q)*invDir;
    float3 radiusT=float3(%s)*abs(invDir);
    float3 firstT=centerT-radiusT,lastT=centerT+radiusT;
    float enterT=max(0.,max(firstT.x,max(firstT.y,firstT.z)));
    float exitT=min(min(nearest,880.),min(lastT.x,min(lastT.y,lastT.z)));
    [branch] if (exitT>enterT && dir.z>.018)
    {
"""%(','.join(map(str,center)),','.join(map(str,half)))


def reflected(deferred=False):
    # Reuse the same hit tests, ordering, and palette for both variants.
    palette={}
    def box(center,half,color):
        if deferred:
            key=palette.setdefault(color,len(palette)+1)
            hit=f"hitC=c; hitH=h; span=b-a; surfaceId={key};"
        else:
            hit=f"""float3 uv=(q+dir*a-c)/h;
        mirror={color};
        coverage=smoothstep(0.,soft,b-a);"""
        return intersect(center,half,hit)

    code="""
float3 q=P-float3(1450.,2225.,.75);
float z=q.z;
float footprint=Wave.z;
float2 rip=Wave.xy;
float2 side=float2(abs(q.x),q.y);
float2 foot=side-float2(210.6,0.);
float broad=1.-smoothstep(-644.,-616.,z);
float2 rim=abs(foot)-float2(23.+8.*broad,31.+11.*broad);
float pier=length(max(rim+7.,0.))+min(0.,max(rim.x,rim.y)+7.)-7.;
float2 lamp=side-float2(222.,-152.);
float2 plinth=abs(lamp)-lerp(float2(13.5,13.5),float2(23.,23.),smoothstep(-626.,-612.,z));
float lampD=length(max(plinth+6.,0.))+min(0.,max(plinth.x,plinth.y)+6.)-6.;
float d=lerp(pier,min(pier,lampD),1.-smoothstep(-582.,-554.,z));
float2 beam=abs(q.xy)-float2(243.,42.);
float crest=length(max(beam,0.))+min(0.,max(beam.x,beam.y));
d=min(d,crest+max(0.,-370.-z)*2.2);
float angle=dot(q.xy,float2(.029,-.042));
float rough=sin(angle+Sec*1.81)+.54*cos(.067*q.x+Sec*.72);
float phase=.236*d-4.7*Sec+1.1*rough+.016*z+1.3*sin(.15*q.x+.07*q.y+Sec);
float breakup=.5+.5*cos(.193*q.x-.079*q.y+1.57*Sec+rough);
rip+=float2(.011,.024)*sin(.31*q.y+2.8*Sec+rough)*(.44+.56*breakup);
float nearBand=exp2(-abs(d)*.023)*(1.-smoothstep(1.2,6.,footprint));
float capillary=nearBand*(.59+.41*sin(phase))*(.6+.4*cos(phase*.52+angle));
float2 drift=lerp(foot,lamp,step(lampD,pier)*step(z,-570.));
rip+=.043*nearBand*sin(phase)*drift/max(1.,length(drift));
float3 n=normalize(float3(rip*.82,1.));
float3 dir=reflect(-Eye,n);
float3 invDir=(step(0.,dir)*2.-1.)/max(abs(dir),.002);
"""
    # The distance fade reaches zero at 880 cm.
    code+="""float nearest=880.;
float3 hitC=float3(0.,0.,0.),hitH=float3(1.,1.,1.);
float span=0.;
int surfaceId=0;
""" if deferred else "float nearest=1.e4;\n"
    code+="""float soft=clamp(2.+footprint*1.4,2.,13.);
float coverage=0.;
float3 mirror=float3(0.,0.,0.);
"""
    code+=cluster((0,0,-314),(260,65,60))
    code+=box((0,0,-277),(258,63,21),"float3(.009,.021,.023)*(.79+.21*sin(uv.x*108.))")
    code+=box((0,0,-335),(241,37,38),"""lerp(float3(.006,.026,.024),float3(.127,.083,.036),
            lerp(.75*smoothstep(.72,.89,abs(uv.z))+.24*saturate(sin(uv.x*33.+uv.z*5.)),
                 .12+.37*smoothstep(.78,.99,abs(uv.y)),step(.999,abs(uv.z))))""")
    code+="    }\n}\n"
    for s in (-1,1):
        code+=cluster((222*s,-55,-533),(38,132,165))
        code+=box((210.6*s,0,-533),(23,31,163),"""lerp(float3(.005,.017,.018),float3(.115,.066,.028),
            .55*smoothstep(.72,.98,cos(uv.z*12.))+.28*smoothstep(.8,1.,abs(uv.x)))""")
        code+="[branch] if(z < -568.) {\n"
        code+=box((222*s,-152,-650),(13.5,13.5,42),"float3(.009,.019,.021)")
        code+=box((222*s,-152,-615),(26,26,4),"float3(.038,.032,.018)")
        code+=box((222*s,-152,-595),(20,20,15),"""lerp(float3(.006,.013,.017),float3(.97,.56,.22),
            (1.-smoothstep(.68,.99,abs(uv.z)))*
            smoothstep(.055,.2,abs(min(abs(uv.x),abs(uv.y))-.33))*
            (1.-smoothstep(.82,.92,min(abs(uv.x),abs(uv.y))))*(.68+.32*breakup))""")
        code+=box((222*s,-152,-574),(29,29,6),"float3(.012,.019,.019)")
        code+="}\n"
        for face in (-1,1):
            code+=box((207.48*s,58.5*face,-407.5),(13,13,17),"""float3(1.22,.73,.31)*(.51+.49*breakup)*
                (1.-smoothstep(.5,1.21,length(float2(min(abs(uv.x),abs(uv.y)),uv.z))))""")
        code+="    }\n}\n"
    if deferred:
        code+="""
[branch] if (surfaceId!=0)
{
    float3 uv=(q+dir*nearest-hitC)/hitH;
    coverage=smoothstep(0.,soft,span);
"""
        for color,key in palette.items():
            test='if' if key==1 else 'else if'
            code+=f"    {test} (surfaceId=={key}) mirror={color};\n"
        code+="}\n"
    code+="""
float fall=(1.-smoothstep(456.,880.,nearest))*smoothstep(.018,.26,dir.z);
float fresnel=pow(1.-saturate(dot(n,Eye)),3.);
float opacity=coverage*fall*(.44+.43*fresnel);
float contact=(1.-smoothstep(1.,8.+rough,abs(d)))*(.52+.46*cos(.35*phase));
float gleam=(contact*.19+capillary*.085)*smoothstep(294.,323.,-z);
float3 glint=float3(.31,.47,.39);
float a=opacity+gleam*(1.-opacity);
float3 color=(mirror*opacity*(1.-gleam)+glint*gleam)/max(.0001,a);
float border=min(965.-abs(q.x),1010.-abs(q.y+300.));
float fade=smoothstep(0.,157.,border)*smoothstep(-700.,-672.,z)*(1.-smoothstep(-293.,-219.,z));
return float4(color,saturate(a*fade));
"""
    return code
