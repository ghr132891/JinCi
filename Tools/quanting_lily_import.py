"""Quanting lily. -JinCiQuantingApply creates missing assets. Omit it to verify."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
import surface_materials as g
from mesh_io import sculpture_manifest, check_sculpture

folder = '/Game/Quanting'
label = 'QuantingLily'


def finish():
    uv = g.node('TextureCoordinate', -1270, -240)
    dye = g.node('VertexColor', -1270, -495)
    pos = g.node('WorldPosition', -1270, 147)
    # The instanced mesh uses UV.x = 2..3 only for individual rolled petals.
    # Transparent-looking margins come from backlighting, without alpha sorting.
    base = g.code('Fine filaments, blush on the petal rim and wax on pads', """
float3 rgb=Paint.rgb;
float pix=max(fwidth(UV.x),fwidth(UV.y))*2.;
if (UV.x>3.5) {
    // Each UV disc has its own cleft angle and rib count. Mirroring the
    // angle around the cleft keeps the ribs aligned after V conversion.
    float id=floor(.5*(UV.x-3.9));
    float2 p=2.*float2(UV.x-4.5-2.*id,UV.y-.5);
    float r=length(p);
    float gap=id<.5 ? .108 : id<1.5 ? .159 : id<2.5 ? .094 : .133;
    float ribs=id<.5 ? 9. : id>1.5 && id<2.5 ? 11. : 10.;
    float arc=(atan2(abs(p.y)+.00001,p.x)-gap)*ribs/(6.283185-2.*gap);
    float delta=abs(frac(arc+.5)-.5);
    float d=delta*r;
    float midrib=1.-smoothstep(.005,.018+pix,d);
    float lateral=abs(frac(8.4*r-3.4*d+.15*sin(arc*5.)+.5)-.5);
    float secondary=(1.-smoothstep(.015,.134,lateral))*(1.-smoothstep(.28,.5,delta));
    float detail=smoothstep(.04,.29,r)*(1.-smoothstep(.83,1.,r));
    float veins=(midrib*.29*(1.-smoothstep(.018,.095,pix))
                 +secondary*.145*(1.-smoothstep(.009,.046,pix)))*detail;
    float2 q=p*float2(14.,18.)+id*2.87;
    float mottle=sin(q.x+1.48*sin(q.y))*cos(.63*q.y-.32*q.x);
    mottle+=.57*sin(2.6*q.x+.6*q.y)*cos(2.31*q.y+q.x)*(1.-smoothstep(.02,.07,pix));
    mottle*=1.-smoothstep(.052,.19,pix);
    return saturate(rgb*(float3(.93,.98,.96)+float3(.163,.092,.058)*mottle
                       +float3(1.58,.87,.52)*veins));
}
float s=2.*UV.x-5.;
float t=saturate(1.-UV.y);
float a=saturate(abs(s));
float phase=s*(19.-6.*t)+.73*sin(t*4.6+s);
float closeup=1.-smoothstep(.41,2.25,fwidth(phase));
float f=cos(phase);
float3 q=P*.29+.37*sin(.18*P.yzx);
float green=.071*dot(sin(q),cos(q.zxy));
if (UV.x<1.8) return saturate(rgb*(1.+green));
float lip=smoothstep(.68,1.,a);
float seam=1.-smoothstep(.02,.138,a);
float3 tint=lerp(float3(1.02,.97,.93),float3(1.,1.02,1.035),t);
return saturate(rgb*tint*(1.-.041*lip+(.114*seam+.062*f)*closeup));
""", -925, -254, UV=uv, Paint=dye, P=pos)
    g.output(base, 'BASE_COLOR')
    g.output(g.code('Thin ivory in transmitted sunlight', """
float pale=smoothstep(.08,.49,Tint.b);
float margin=smoothstep(.57,1.,abs(UV.x*2.-5.))*step(1.8,UV.x)*(1.-step(3.5,UV.x));
return saturate(Tint.rgb*lerp(float3(.37,.46,.29),float3(.67,.47,.42),pale)*(.88+.29*margin));
""", -441, -22, Tint=base, UV=uv), 'SUBSURFACE_COLOR')
    g.output(g.code('Soft reflected skylight', """
return Tint.rgb*float3(.093,.103,.115);
""", -432, 166, Tint=base), 'EMISSIVE_COLOR')
    g.output(g.code('Waxy pads and soft petals', """
return UV.x>3.5 ? .69 : UV.x>1.8 ? .67 : .46;
""", -441, 374, 1, UV=uv), 'ROUGHNESS')
    g.output(g.code('Diffuse leaf cuticle', """
return UV.x>3.5 ? .14 : .27;
""", -441, 524, 1, UV=uv), 'SPECULAR')


def make_material(apply):
    name = 'M_'+label
    path = folder+'/'+name
    model = next(getattr(u.MaterialShadingModel, key) for key in dir(u.MaterialShadingModel)
                 if key.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert apply, path
        g.mat = g.tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
        g.mat.set_editor_property('shading_model', model)
        g.mat.set_editor_property('two_sided', True)
        g.mat.set_editor_property('used_with_instanced_static_meshes', True)
        finish()
        assert g.al.save_loaded_asset(g.mat, False)
    mat = g.al.load_asset(path)
    assert mat and mat.get_editor_property('used_with_instanced_static_meshes')
    assert mat.get_editor_property('two_sided') and mat.get_editor_property('shading_model')==model
    return mat


def install(apply):
    src = root/'Saved/Quanting/mesh'
    info = sculpture_manifest(src, folder, [label], apply)
    leaf = make_material(apply)
    check_sculpture(src, folder, [label], {'Leaf':leaf}, info, apply, 'JC_QUANTING_LILY')
    mesh = u.load_asset(folder+'/SM_'+label)
    assert mesh.get_num_sections(0)==1 and mesh.get_material(0)==leaf
    assert 3955<=mesh.get_num_triangles(0)<=3964
    box = mesh.get_bounding_box()
    assert abs(box.min.z+4.141)<.15 and abs(box.max.z-15.659)<.15,box
    geo = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not geo.get_editor_property(key),key
    u.log(f'JC_QUANTING_LILY_OK apply={int(apply)} instanced=1 collision=0')


if __name__=='__main__':
    install('-jinciquantingapply' in u.SystemLibrary.get_command_line().lower())
