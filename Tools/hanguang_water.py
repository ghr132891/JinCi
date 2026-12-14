"""Hanguang. Local reflection of the lantern bays and the two waterwheel stations.

Positions are centimetres from Palace::Third. Use the same bay pitch as
DressCistern and the actual lantern offsets from hanguang_frame and Lamp.
No scene capture, new shadow lights or per-frame lamp array uploads.
"""
from surface_materials import code, output


def reflection(p, wave, eye, depth, t):
    # Intersect the view ray with the first positive wall plane. Calculate
    # lantern parallax using a second (nearer) plane, 114 cm inside each bay.
    wall=code('Paired shutters and silk lanterns',"""
float3 r=reflect(-Eye,N);
float2 wallSign=step(0.,r.xy)*2.-1.;
float2 inv=1./max(abs(r.xy),.0001);
float2 distanceToPlane=(1757.-P.xy*wallSign)*inv;
float face=step(distanceToPlane.y,distanceToPlane.x);
float travel=max(.0,min(distanceToPlane.x,distanceToPlane.y));
float3 hit=P+travel*r;
float u=lerp(hit.y,hit.x,face);
float z=hit.z;
float x=abs(frac(u/756.)-.5)*756.;
float pier=smoothstep(311.,348.,x);
float beam=1.-smoothstep(35.,61.,abs(z-559.));
float cornice=1.-smoothstep(31.,63.,abs(z-944.));
float2 win=1.-smoothstep(float2(277.,108.),float2(307.,133.),float2(x,abs(z-754.)));
float pane=win.x*win.y;
float mullion=smoothstep(5.,15.,abs(frac(x/150.+.5)-.5)*150.);
float rail=smoothstep(6.,20.,abs(abs(z-744.)-71.));
float3 aperture=lerp(float3(.183,.336,.395),float3(.417,.19,.057),smoothstep(132.,167.,x));
float3 stone=lerp(float3(.038,.072,.087),float3(.129,.164,.15),pier);
float3 post=lerp(stone,float3(.139,.049,.021),smoothstep(298.,339.,z)*pier);
float3 bay=lerp(post,float3(.071,.029,.017),max(beam,cornice));
bay+=pane*aperture*(.27+.73*mullion*rail);
float dl=71.*lerp(inv.x,inv.y,face);
float lampX=abs(frac((u-dl*lerp(r.y,r.x,face))/756.)-.5)*756.;
float lampZ=z-dl*r.z-746.;
float2 sep=float2(lampX/41.,lampZ/57.);
float cone=dot(sep,sep);
float silk=exp2(-1.39*cone)+.188*exp2(-.173*cone);
float3 glow=float3(1.,.435,.127)*silk*step(dl,travel);
float overhead=smoothstep(967.,1250.,z);
// Keep dark post divisions in the wooden ceiling above the light bays.
float ridge=smoothstep(298.,369.,x);
float slat=.5+.5*sin(.0142*z+.1*r.x);
float3 vault=lerp(float3(.012,.025,.033),float3(.046,.041,.033),slat*(1.-ridge));
return lerp(bay+glow*1.42,vault,overhead);
""",-1092,-531,P=p,N=wave,Eye=eye)
    # Light centres for the four platform lamps and the pair at floor
    # level. Thin, warmer cores break up into a wider penumbra on ripples.
    lamps=code('Station lamps across the water',"""
float3 r=reflect(-Eye,N);
float energy=0.;
float3 lamps[6]={float3(1050.,538.,372.),float3(-1050.,538.,252.),
                 float3(825.,1520.,371.),float3(-825.,1520.,371.),
                 float3(433.,-1070.,120.),float3(-433.,-1070.,120.)};
[unroll] for (int i=0;i<6;++i)
{
    float3 v=lamps[i]-P;
    float inv=rsqrt(.1+dot(v,v));
    float3 d=v*inv;
    float side=d.x*r.y-d.y*r.x;
    float dist=dot((d-r)*float3(.62,.62,.43),d-r)+1.7*side*side;
    float core=exp2(-579.*dist);
    float penumbra=saturate(1.-dist*18.);
    energy+=(core+.13*penumbra*penumbra)*step(.01,v.z)*saturate(inv*617.);
}
return energy*(.69+.31*smoothstep(.01,.065,abs(N.y-N.x)));
""",-1114,74,1,P=p,N=wave,Eye=eye)
    # The smooth Fresnel term reflects distant clerestories. In the centre
    # lift only the submerged silhouette, keeping the three seal strokes clear.
    light=code('Water edge and broken reflections',"""
float facing=saturate(dot(Eye,N));
float fres=pow(1.-facing,3.82);
float2 q=float2(abs(P.x),P.y);
float2 box=abs(q-float2(1240.,607.4))-float2(257.5,282.4);
float shore=length(max(box,0.))+min(max(box.x,box.y),0.);
float bank=1.-smoothstep(0.,92.,max(shore,0.));
float3 r=reflect(-Eye,N);
float sky=pow(saturate(dot(r,normalize(float3(-.32,-.55,.84)))),62.);
float crest=smoothstep(.034,.104,abs(N.y+.59*N.x));
float film=.47+.31*sin(.11*P.x+.05*P.y+1.56*T+26.*N.x);
float edge=(1.-smoothstep(.006,.068,D))*(.128+.51*crest);
float contact=(1.-smoothstep(.2,5.,abs(shore)))*film;
contact*=smoothstep(0.,17.,(P.x>0.?270.:150.)-P.z);
float3 depth=lerp(float3(.012,.064,.06),float3(.003,.019,.025),D);
float3 ink=depth*(.84+1.59*N.x+.25*N.y);
float3 bounce=Wall*(.138+.79*fres)*(1.-.68*bank);
float2 station=q-float2(1050.,538.);
float ripple=sin(.164*length(station)-1.83*T+17.*N.x);
bounce*=1.+.071*ripple+.24*N.y;
float3 warm=float3(.84,.413,.141)*L;
return ink+bounce+warm+float3(.118,.284,.327)*(edge+.56*contact+crest*.047+sky*(.131+.83*crest));
""",-514,-142,N=wave,D=depth,Eye=eye,Wall=wall,L=lamps,P=p,T=t)
    output(light,'EMISSIVE_COLOR')
    output(code('Shallow water over the treads',"""
float ripple=smoothstep(.046,.117,abs(N.x-N.y));
float edge=1.-smoothstep(.0,.064,D);
float encounter=1.-smoothstep(189.,435.,length(P.xy));
float grazing=pow(1.-saturate(dot(Eye,N)),2.);
return saturate(.127+.857*smoothstep(.128,.975,D)+.132*ripple+.31*edge+.15*grazing-.075*encounter);
""",-548,467,1,N=wave,D=depth,P=p,Eye=eye),'OPACITY')


def radiance(v,p):
    # Separate silk (114 cm in front of the wall) from the warm paper
    # windows behind it, without adding a material slot or a light per bay.
    return code('Lantern silk and screened daylight',"""
float3 q=P.xyz+float3(0.,5030.,4200.);
float face=max(abs(q.x),abs(q.y));
float u=abs(q.x)>abs(q.y)?q.y:q.x;
float paper=smoothstep(1723.,1743.,face);
float variation=.82+.18*sin(floor(u/756.)*4.29+1.1*sign(q.x));
float fibers=.94+.06*sin(q.z*1.37+sin(.112*u));
float core=1.-smoothstep(5.,42.,abs(q.z-745.));
float3 lamp=C.rgb*(1.52+1.37*core)*float3(1.,.78,.52);
float3 frame=C.rgb*float3(.51,.57,.67)*(.59+.29*core);
return lerp(lamp,frame,paper)*variation*fibers;
""",-590,124,C=v,P=p)


def patina(slot,base,p,frost,tex):
    if slot=='Bed':
        return code('Landing shadows and wet tile joints',"""
float2 q=float2(abs(P.x),P.y);
float2 rel=abs(q-float2(1240.,607.4))-float2(257.5,282.4);
float station=length(max(rel,0.));
float apron=length(max(abs(q-float2(680.,621.))-float2(175.,244.),0.));
float wall=1800.-max(abs(P.x),abs(P.y));
float foot=length(float2(q.x-135.,abs(q.y-631.)-143.))-17.;
float shade=exp2(-max(0.,min(min(station,apron),min(wall,foot)))*.029);
float fleck=smoothstep(.38,.56,G.r+.095*sin(.24*P.y));
return C*(1.-.54*shade)*lerp(float3(.88,.94,.98),float3(1.18,1.067,.951),fleck);
""",-352,-551,C=base,G=tex,P=p)
    if slot=='Stone':
        return code('Pitted stone and rusty tide lines',"""
float3 q=P.xyz;
float3 u=q*float3(.325,.261,.257)+.82*sin(.116*q.zxy+G.g*4.);
float crumb=.333*dot(sin(u+u.zxy),cos(u.yzx*1.71));
float aa=1.-smoothstep(.54,2.86,length(fwidth(q)));
float pits=smoothstep(.29,.62,crumb+.19*G.b)*aa;
float warmth=smoothstep(.25,.73,G.r+.057*crumb);
float3 stone=C*lerp(float3(.876,.972,.99),float3(1.26,1.113,.924),warmth);
float split=smoothstep(.15,.78,sin(.073*q.z+.007*q.x+1.27*G.r+.55*crumb));
return stone*(.935-.19*pits+.082*split)+F.z*float3(.021,.011,.007);
""",-348,-538,C=base,G=tex,P=p,F=frost)
    if slot=='Moss':
        return code('Fern tip and wet leaf', 'return C*float3(1.04,1.09,.98)*(1.12-.32*F.x);',
                    -346,-540,C=base,F=frost)
    if slot=='Carving':
        return code('Old edge metal',"""
float salt=smoothstep(.29,.63,G.r+.2*F.y);
return lerp(C*float3(1.29,1.03,.79),float3(.026,.108,.087),salt*.44);
""",-355,-541,C=base,G=tex,F=frost)
    return code('Worn lacquer', 'return C*float3(1.16,.99,.86)*(.83+.35*G.g);',-361,-537,C=base,G=tex)


def bounce(emit,base,p,frost,level):
    # Brush light on the two sets of treads and the posts. Simulate a
    # short-range falloff from the wheel lamps with no extra shadow maps.
    return code('Warm lamp spill and overhead slit',"""
float2 q=float2(abs(P.x),P.y);
float3 lamp=float3(1050.,538.,P.x>0.?372.:252.);
float3 d=float3(q,P.z)-lamp;
float3 a=float3(q,P.z)-float3(825.,1520.,371.);
float nearLamp=exp2(-min(dot(d,d),dot(a,a))*.000038);
float2 pier=abs(P.xy);
float u=min(pier.x,pier.y);
float bay=abs(frac(u/756.)-.5)*756.;
float height=abs(P.z-735.);
float curtain=saturate((max(pier.x,pier.y)-1510.)/166.);
float silk=curtain*exp2(-bay*bay*.000054-height*height*.000022);
float treads=exp2(-abs(q.x-680.)*.0077-abs(q.y-674.)*.005);
float deep=1.-smoothstep(-30.,28.,P.z-H);
float3 cool=float3(.163,.207,.232)*(.43+treads)*(1.-.56*deep);
float3 warm=float3(.889,.417,.121)*(nearLamp*1.17+.76*silk);
float mask=.67+.33*(1.-F.x);
return E+mask*C*(cool+warm)+F.w*float3(.046,.059,.051)*nearLamp;
""",-241,857,E=emit,C=base,P=p,F=frost,H=level)
