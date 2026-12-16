"""West-court leaf graph. UV tags distinguish live tips from static ground litter."""
import unreal as u
import surface_materials as g

edge="""
// Clip only the outer margins of the curved geometry. Tip and petiole
// stay continuous. Suppress small serrations below their screen footprint.
float2 pw=fwidth(UV.xy);
if (UV.x<40. || UV.x>41.) return 1.;
float x=(UV.x-40.5)*2.;
float t=saturate(UV.y);
float fine=1.-smoothstep(.015,.063,pw.y);
float tooth=frac(t*14.+.19*sign(x));
float taper=sin(3.141593*t)*(.88-.13*t+.035*sign(x));
float bite=(.018+.027*tooth)*fine*sin(t*3.141593);
return saturate(.5+4.*(taper+.018-bite-abs(x)));
"""
colour="""
float2 footprint=fwidth(UV.xy);
float3 base=Dye.rgb;
if(UV.x>=40. && UV.x<=41.) {
    float x=(UV.x-40.5)*2.;
    float t=saturate(UV.y);
    float a=abs(x);
    float w=footprint.x*2.;
    float ridge=(1.-smoothstep(.0,.054+w,a))*.054/(.054+w);
    float phase=(t-.168*a-.041*x-.095*a*a)*6.5;
    float speckle=sin(177.*t+41.*x)*cos(119.*x-47.*t);
    float patina=.5+.28*sin(29.*t-8.*x)+.22*cos(23.*x+38.*t);
    float granular=speckle*(1.-smoothstep(.018,.073,footprint.y));
    float dw=6.5*footprint.y+2.4*w;
    float lines=(1.-smoothstep(0.,.058+dw*.62,abs(frac(phase+.5)-.5)))*.058/(.058+.51*dw);
    float detail=1.-smoothstep(.10,.51,dw);
    float age=smoothstep(.28,.92,t)*.18;
    base*=lerp(float3(.87,1.02,.91),float3(1.42,1.24,.79),age);
    base*=float3(.86,.75,.85)*(.81+.30*patina+.14*granular);
    base+=float3(.065,.081,.029)*(.84*ridge+1.26*lines*detail);
    float margin=abs(x)/max(.025,sin(t*3.141593)*(.88-.13*t));
    float wear=smoothstep(.68,.99,margin)*smoothstep(.39,.89,patina+.18*granular);
    base=lerp(base,base*float3(1.45,.77,.42),wear);
}
return saturate(base);
"""
wind="""
float shrub=step(40.,UV.x)*step(UV.x,41.);
float grass=step(44.,UV.x)*step(UV.x,45.);
float gust=sin(dot(P.xy,float2(.0024,-.0017))+P.z*.0029-Sec*1.83);
float flick=sin(dot(P.xy,float2(.046,.039))-.015*P.z+Sec*3.74);
float movement=Weight*(grass*2.15+shrub*.93);
return movement*float3(.78*gust+.20*flick,.41*gust-.25*flick,.21*flick-.14*gust);
"""
transmit="""
float fresh=step(40.,UV.x);
return C*float3(.71,.85,.46)*lerp(.08,.43,fresh);
"""
ambient="""
return C*float3(.085,.12,.145)*step(40.,UV.x);
"""


# The reverse side carries a cooler, less reflective bloom.
back="""
float live=step(40.,UV.x)*step(UV.x,41.);
float underside=live*saturate(-Facing);
return C*lerp(float3(1.,1.,1.),float3(.68,.82,.74),underside);
"""
filtered="""
float live=step(40.,UV.x)*step(UV.x,41.);
float amount=lerp(.08,.43,step(40.,UV.x));
return C*lerp(float3(.71,.85,.46),float3(.47,.71,.29),live)*amount;
"""


def leaf(apply,zhiya=False):
    series='Zhiya' if zhiya else 'Xiye'
    folder='/Game/'+series
    path=folder+'/M_'+series+'Leaf'
    transmission=filtered if zhiya else transmit
    foliage=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
                 if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.M=folder
        g.start(series+'Leaf')
        g.mat.set_editor_property('shading_model',foliage)
        g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        g.mat.set_editor_property('opacity_mask_clip_value',.50)
        uv=g.node('TextureCoordinate',-1550,-350)
        dye=g.node('VertexColor',-1550,20)
        sec=g.node('Time',-1550,420)
        pos=g.node('WorldPosition',-1550,620)
        c=g.code('Filtered midrib and secondary veins',colour,-1020,-440,Dye=dye,UV=uv)
        if zhiya:
            facing=g.node('TwoSidedSign',-980,-650)
            c=g.code('Cool wax on leaf underside',back,-695,-580,C=c,UV=uv,Facing=facing)
        g.output(c,'BASE_COLOR')
        g.output(g.code('Soft serrated margin',edge,-1120,-810,1,UV=uv),'OPACITY_MASK')
        g.output(g.code('Transmission through the lamina',transmission,-570,-230,C=c,UV=uv),'SUBSURFACE_COLOR')
        g.output(g.code('Sky under the canopy',ambient,-570,20,C=c,UV=uv),'EMISSIVE_COLOR')
        g.output(g.code('Pinned leaves, sedges and still litter',wind,-840,380,
                        P=pos,Sec=sec,Weight=(dye,'A'),UV=uv),'WORLD_POSITION_OFFSET')
        g.scalar(.788,'ROUGHNESS',770)
        g.scalar(.044 if zhiya else .128,'SPECULAR',900)
        g.finish()
    m=u.load_asset(path)
    assert m and m.get_editor_property('two_sided') and m.get_editor_property('shading_model')==foliage
    graph=[n.get_editor_property('code') for n in g.mel.get_material_expressions(m)
           if isinstance(n,u.MaterialExpressionCustom)]
    assert m.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
    expected=[colour,wind,transmission,ambient,edge]
    if zhiya: expected.append(back)
    assert sorted(graph)==sorted(expected)
    return m
