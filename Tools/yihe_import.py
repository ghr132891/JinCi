"""UE 5.9. Verify by default. -JinCiDetail -JinCiYiheApply adds missing assets."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
import surface_materials as g
from mesh_io import sculpture_manifest, check_sculpture

folder = '/Game/Yihe'
parts = ['YiheBank', 'YiheLilies']


def finish():
    uv = g.node('TextureCoordinate', -1440, -110)
    dye = g.node('VertexColor', -1440, -340)
    pos = g.node('WorldPosition', -1440, 261)
    clock = g.node('Time', -1440, 534)
    # Only the curved blades move. Fixed bases, stems, lilies and the
    # folded pad margins retain their contact with the moving waterline.
    g.output(g.code('Pond breeze from root to tip', """
float mask=1.-step(.6,abs(UV.x-.5));
float t=saturate(1.-UV.y);
float wind=sin(dot(P.xy,float2(.012,.018))+TimeSec*1.71);
wind+=.34*sin(dot(P.xy,float2(.042,-.055))+P.z*.057+TimeSec*2.9);
float sway=.16+1.13*smoothstep(153.,214.,P.z);
return float3(.88,.39,-.078)*wind*t*t*sway*mask;
""", -890, 620, UV=uv, P=pos, TimeSec=clock), 'WORLD_POSITION_OFFSET')
    base = g.code('Veins following each fold and blade', """
float3 rgb=Paint.rgb;
float u=UV.x;
float t=saturate(1.-UV.y);
float pixel=max(fwidth(UV.x),fwidth(UV.y));
float detail=1.-smoothstep(.008,.061,pixel);
if (u>3.8 && u<9.2)
{
    // The three pad sizes have 13, 10 and 7 radial ribs respectively.
    float tile=floor((u-3.8)*.5);
    float2 p=2.*float2(u-(4.5+2.*tile),.5-UV.y);
    float r=length(p);
    float angle=atan2(p.y,p.x+1.e-6);
    float arc=(angle+6.283185*step(angle,0.)-.16)*(13.-3.*tile)/(6.283185-.32);
    float d=abs(frac(arc+.5)-.5);
    float rib=(1.-smoothstep(.004,.037+pixel,d*r))*smoothstep(.04,.23,r);
    float fine=abs(frac(9.*r-1.53*d+.18*sin(arc*6.283185)+.5)-.5);
    float lateral=(1.-smoothstep(.02,.116,fine))*(1.-smoothstep(.24,.49,d));
    float vein=(.19*rib+.106*lateral)*detail*(1.-smoothstep(.82,.992,r));
    float2 q=p*float2(17.,15.)+tile;
    float speckle=sin(q.x+1.81*sin(q.y))*cos(.72*q.y-.42*q.x);
    speckle+=.5*cos(q.y*3.23+q.x)*sin(q.x*2.7)*detail;
    float tarnish=smoothstep(.58,1.,r)*smoothstep(.12,1.1,speckle);
    rgb*=1.+float3(.138,.072,.04)*speckle*(1.-smoothstep(.06,.17,pixel));
    rgb*=1.+float3(.51,-.09,-.15)*tarnish+float3(1.35,.87,.52)*vein;
    return saturate(rgb);
}
if (abs(u-2.5)<.6)
{
    float s=2.*u-5.;
    float fibre=cos(s*(23.-8.*t)+.87*sin(5.*t+s))+.37*cos(41.*s-2.33*t);
    float seam=1.-smoothstep(.018,.149,abs(s));
    return saturate(rgb*(1.+detail*(.058*fibre+.075*seam)));
}
float3 q=P*.207+.35*sin(.17*P.yzx);
float mottling=.061*dot(sin(q),cos(q.zxy));
if (abs(u-.5)<.6)
{
    float s=2.*u-1.;
    float mid=1.-smoothstep(.009,.116,abs(s));
    float side=1.-smoothstep(.016,.13,abs(frac(t*8.5-1.8*abs(s)+.5)-.5));
    float thread=cos(32.*s+.5*sin(6.*t));
    float ribs=(.22*mid+.088*side+.045*thread)*detail;
    rgb*=1.+float3(1.33,1.,.58)*ribs;
}
return saturate(rgb*(1.+mottling));
""", -944, -277, UV=uv, Paint=dye, P=pos)
    g.output(base, 'BASE_COLOR')
    g.output(g.code('Thin petal rims and transmitted sunlight', """
float pale=smoothstep(.08,.52,Tint.b);
float rim=smoothstep(.48,1.,abs(UV.x*2.-5.))*(1.-step(.6,abs(UV.x-2.5)));
return saturate(Tint.rgb*lerp(float3(.39,.51,.28),float3(.69,.45,.39),pale)*(.91+.24*rim));
""", -430, -60, Tint=base, UV=uv), 'SUBSURFACE_COLOR')
    g.output(g.code('Reflected sky in the shadows', """
return Tint.rgb*float3(.083,.094,.102);
""", -430, 100, Tint=base), 'EMISSIVE_COLOR')
    g.output(g.code('Waxy pad, reed, and velvet petal', """
float pad=step(3.8,UV.x)*(1.-step(9.2,UV.x));
return lerp(abs(UV.x-2.5)<.6 ? .66 : .57,.39+.12*saturate(Tint.g),pad);
""", -430, 245, 1, Tint=base, UV=uv), 'ROUGHNESS')
    g.output(g.code('Leaf cuticle', """
return (UV.x>3.8 && UV.x<9.2) ? .31 : .18;
""", -430, 426, 1, UV=uv), 'SPECULAR')


def leaf_material(apply):
    name = 'M_YiheLeaf'
    path = folder+'/'+name
    model = next(getattr(u.MaterialShadingModel,key) for key in dir(u.MaterialShadingModel)
                 if key.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert apply, path
        g.mat = g.tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        g.mat.set_editor_property('shading_model',model)
        g.mat.set_editor_property('two_sided',True)
        finish()
        assert g.al.save_loaded_asset(g.mat,False)
    mat = g.al.load_asset(path)
    assert mat.get_editor_property('two_sided') and mat.get_editor_property('shading_model')==model
    custom = [n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)]
    assert len(custom)==6
    return mat


def install(apply):
    src = root/'Saved/Yihe/mesh'
    info = sculpture_manifest(src,folder,parts,apply)
    mats = {'Leaf':leaf_material(apply), 'Stone':u.load_asset('/Game/Tingying/M_TingyingStone'),
            'Wood':u.load_asset('/Game/Yuzhao/M_YuZhaoWood')}
    assert all(mats.values())
    # The Python commandlet does not construct interactive editor subsystems.
    # Both LOD helpers operate on the supplied mesh, without editor state.
    editor = u.get_default_object(u.StaticMeshEditorSubsystem)
    check_sculpture(src,folder,parts,mats,info,apply,'JC_YIHE')
    for name in parts:
        mesh = u.load_asset(folder+'/SM_'+name)
        body = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
        for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
            assert not body.get_editor_property(key),key
        if name == 'YiheLilies':
            # Half precision collapses narrow UV triangles on rolled pad rims.
            settings = editor.get_lod_build_settings(mesh,0)
            key = next(k for k in dir(settings) if k.replace('_','')=='usefullprecisionuvs')
            if apply and not settings.get_editor_property(key):
                settings.set_editor_property(key,True)
                editor.set_lod_build_settings(mesh,0,settings)
                assert g.al.save_loaded_asset(mesh,False)
            assert editor.get_lod_build_settings(mesh,0).get_editor_property(key)
            assert 125740<=mesh.get_num_triangles(0)<=125990
        else:
            assert 144260<=mesh.get_num_triangles(0)<=144546
    u.log(f'JC_YIHE_PLANTS apply={int(apply)} meshes=2 collision=0 full_pad_uv=1')


if __name__=='__main__':
    install('-jinciyiheapply' in u.SystemLibrary.get_command_line().lower())
