"""Attach the distant models to the original finishes. Default read-only."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import yihe_water
from mesh_io import sculpture_manifest, check_sculpture

folder = '/Game/Chengting'
parts = ['ChengtingBank','ChengtingLilies']


def surface_parameters():
    tide = SimpleNamespace(**vars(yihe_water._TIDE))
    # The projected footprint is cm per pixel. Stabilize grazing reflections
    # without changing the normals for nearby glints or the contact field.
    tide.ray = """
float screened=smoothstep(2.6,14.,Wave.w);
float3 N=normalize(float3(Wave.xy*(1.-.39*screened),Wave.z));
float3 R=reflect(-Eye,N);
return float3(R.xy,max(.0001,R.z));
"""
    # The previous alpha function is exactly zero at and beyond this height.
    # Reject sky rays before sampling the four banks or evaluating wet stone.
    tide.shell = '[branch] if(Coord.z>=398.) return float4(0.,0.,0.,0.);\n'+tide.shell
    return tide


def water(apply):
    tide = surface_parameters()
    mat = yihe_water.make_water(apply,folder=folder,name='ChengtingWater',tide=tide)
    custom = [n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
              if isinstance(n,u.MaterialExpressionCustom)]
    assert tide.ray in custom and tide.shell in custom


def install(apply):
    src = root/'Saved/Chengting/mesh'
    info = sculpture_manifest(src,folder,parts,apply)
    mats = {'Stone':u.load_asset('/Game/Tingying/M_TingyingStone'),
            'Leaf':u.load_asset('/Game/Yihe/M_YiheLeaf'),
            'Wood':u.load_asset('/Game/Yuzhao/M_YuZhaoWood')}
    assert all(mats.values())
    check_sculpture(src,folder,parts,mats,info,apply,'JC_CHENGTING')
    for label,count in zip(parts,(101956,23422)):
        mesh = u.load_asset(folder+'/SM_'+label)
        near = u.load_asset('/Game/Yihe/SM_'+label.replace('Chengting','Yihe'))
        slots = lambda m:[str(s.material_slot_name) for s in m.static_materials]
        assert slots(mesh)==slots(near)
        assert count-20 <= mesh.get_num_triangles(0) <= count
        a,b = mesh.get_bounding_box(),near.get_bounding_box()
        assert (a.min-b.min).length()<3 and (a.max-b.max).length()<3, (a,b)
        agg = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
        for k in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
            assert not agg.get_editor_property(k)
    water(apply)
    u.log(f'JC_CHENGTING_READY apply={int(apply)} meshes=2 collision=0')


if __name__=='__main__':
    install('-jincichengtingapply' in u.SystemLibrary.get_command_line().lower())
