"""Additional opaque surfaces for the detail meshes. No changes to shared materials."""
import unreal as u

FOLDER='/Game/Atelier'
HERO={'Silk':'M_ShenTingBrocade','Skin':'M_ShenTingFace','Bronze':'M_ChasedBronze'}
WILLOW={'Skin':'M_ShenTingPeach','Lacquer':'M_ShenTingJet'}
RIGGED=set(HERO.values())|set(WILLOW.values())
NEWT={'Lacquer':'M_NewtSkin','Bronze':'M_ChasedBronze'}
# Garment UVs follow the bones. The newt FBXs share a rest-space origin, so
# the marbling continues through the skin folds, jaw and tail when at rest.
SWATCHES={
    'M_ShenTingPeach': (False,0.,.285, """
// Softly modulate the painted planes. Attenuate microstructure outside
// macro shots so the temple and forehead do not form a regular screen.
float2 p=ST.xy*38.;
float2 cells=p*float2(13.1,17.7);
float fade=1.-smoothstep(.5,2.3,length(fwidth(cells)));
float grain=sin(cells.x+1.9*sin(cells.y*1.21))*sin(cells.y+1.4*cos(cells.x*.71));
float warm=smoothstep(.04,.27,Dye.r-Dye.b)*smoothstep(.26,.65,Dye.r);
float3 base=Dye.rgb*lerp(float3(1.,1.,1.),float3(1.105,1.081,1.068),warm);
return float4(base*(1.+.008*grain*fade),.58-.065*warm+.021*fade*grain);
"""),
    'M_ShenTingJet': (False,.025,.405, """
// Shared by hair, jade, the dark iris, belts and boots. Narrow cool
// highlights on combed hair, a tighter specular lobe on the jade.
float3 dyed=Dye.rgb;
float fiber=smoothstep(.001,.012,dyed.b-dyed.r)*(1.-smoothstep(.04,.09,dyed.g));
float jade=smoothstep(.015,.11,dyed.g-dyed.r);
float2 p=ST.xy*38.;
float phase=p.x*17.3+1.95*sin(1.21*p.y+.83*sin(2.29*p.x));
float thread=sin(phase)*cos(phase*.61)*(1.-smoothstep(.5,2.6,fwidth(phase)));
float3 base=dyed*(1.+fiber*(.21+.13*thread));
return float4(base,.405+.046*fiber-.116*jade+.034*thread*fiber);
"""),
    'M_ShenTingBrocade': (False,0.,.34, """
float2 cm=ST.xy*38.;
float2 yarn=cm*float2(23.8,19.);
float fade=1.-smoothstep(.9,5.,length(fwidth(yarn)));
float twill=(sin(yarn.x)*cos(yarn.y)+.45*sin(yarn.x*.5+yarn.y))*fade;
float2 tile=cm*float2(1.08,1.72);
float flow=cos(tile.x+tile.y)*cos(tile.x-tile.y);
float damask=(1.-smoothstep(.02,.15,abs(flow-.41)))*(1.-smoothstep(.22,1.38,length(fwidth(tile))));
float thread=sin(cm.y*4.+1.5*sin(cm.x*.52))*.022*(1.-smoothstep(.4,2.,length(fwidth(cm*4.))));
float3 dyed=Dye.rgb*(1.06+.073*twill+thread+.108*damask);
return float4(dyed, .65-.055*twill-.078*damask);
"""),
    'M_ShenTingFace': (False,0.,.34, """
float2 p=ST.xy*38.;
float dither=sin(p.x*34.+sin(p.y*45.))*sin(p.y*33.);
float pore=dither*(1.-smoothstep(.6,3.8,length(fwidth(p*34.))));
float warm=saturate((Dye.r-Dye.b)*5.)*smoothstep(.06,.33,Dye.r);
float3 skin=Dye.rgb*lerp(float3(1.,1.,1.),float3(1.13,1.075,1.045),warm);
return float4(skin*(1.+pore*.025),.545+.035*pore);
"""),
    'M_ChasedBronze': (False,.69,.47, """
float2 p=ST.xy*38.;
float fine=(1.-smoothstep(.55,3.,length(fwidth(p*9.))))*sin(11.*p.x+sin(9.*p.y))*sin(7.6*p.y);
float cloud=sin(2.25*p.x+.7*sin(p.y))*sin(1.77*p.y+.45*sin(p.x*3.));
float3 old=lerp(Dye.rgb,Dye.g*float3(.41,.89,.80),.13*smoothstep(.3,.94,cloud));
return float4(old*(1.+.035*fine-.035*cloud),.32+.05*cloud+.064*fine);
"""),
    'M_NewtSkin': (True,.015,.58, """
float3 p=ST.xyz;
float3 q=p*float3(.052,.068,.091);
float3 bend=sin(q.zxy*1.44+cos(q.yzx*1.07));
q+=.51*bend;
float lobe=dot(sin(q.xyz*3.7+q.yzx),cos(q.yzx*2.83+q.zxy))*.333;
float bands=dot(sin(1.87*q.zxy+q.yzx),cos(q.xyz*1.28))*.333;
float variegation=smoothstep(.03,.57,lobe+.43*bands);
float3 grain=p*float3(1.93,2.45,2.73)+bend;
float AA=1.-smoothstep(.6,3.,length(fwidth(grain)));
float spots=dot(sin(grain.xyz+sin(grain.zxy)),cos(grain.yzx))*.333;
float pores=(smoothstep(.43,.75,spots)-.093)*AA;
float dorsal=smoothstep(8.,51.,p.z);
float pigment=smoothstep(.004,.031,max(Dye.r,max(Dye.g,Dye.b)));
float3 mottled=Dye.rgb*(1.+.31*bands+.34*lobe+.24*pores);
float3 oxidized=float3(.082,.060,.041);
float3 tone=lerp(mottled,oxidized,.49*dorsal*variegation*pigment);
float scab=smoothstep(.23,.65,spots+.24*bands)*AA;
tone*=.91+.38*scab+.17*spots*AA;
float glaze=.35-.093*bands+.073*lobe-.075*dorsal-.093*pores+.11*scab;
return float4(tone,clamp(glaze,.19,.43));
""")
}

def make(name,allow_create,*,folder=FOLDER,instanced=False,double_sided=False):
    path=folder+'/'+name
    lib=u.EditorAssetLibrary
    if lib.does_asset_exist(path):
        obj=lib.load_asset(path)
        assert isinstance(obj,u.Material) and obj.get_editor_property('used_with_skeletal_mesh')==(name in RIGGED)
        return obj
    assert allow_create,path
    mat=u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert mat
    local,metal,spec,code=SWATCHES[name]
    mat.set_editor_property('two_sided',double_sided or name=='M_ShenTingBrocade')
    if instanced:
        mat.set_editor_property('used_with_instanced_static_meshes',True)
    mat.set_editor_property('used_with_skeletal_mesh',name in RIGGED)
    edit=u.MaterialEditingLibrary
    def node(kind,x,y,**options):
        n=edit.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
        assert n,kind
        for k,v in options.items():
            n.set_editor_property(k,v)
        return n
    def connect(n,key):
        assert edit.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+key))
    inputs=[]
    for key in ('Dye','ST'):
        inp=u.CustomInput()
        inp.set_editor_property('input_name',key)
        inputs.append(inp)
    finish=node('Custom',-675,-125,inputs=inputs,description=name,code=code,
                output_type=u.CustomMaterialOutputType.CMOT_FLOAT4)
    assert edit.connect_material_expressions(node('VertexColor',-1000,-210),'',finish,'Dye')
    assert edit.connect_material_expressions(node('LocalPosition' if local else 'TextureCoordinate',-1000,50),'',finish,'ST')
    for pin,channel,y in [('BASE_COLOR',False,-195),('ROUGHNESS',True,40)]:
        select=node('ComponentMask',-310,y,r=not channel,g=not channel,b=not channel,a=channel)
        assert edit.connect_material_expressions(finish,'',select,'')
        connect(select,pin)
    connect(node('Constant',-260,210,r=metal),'METALLIC')
    connect(node('Constant',-260,365,r=spec),'SPECULAR')
    assert lib.save_loaded_asset(mat,False)
    u.log('JC_ATELIER_MATERIAL '+name)
    return mat
