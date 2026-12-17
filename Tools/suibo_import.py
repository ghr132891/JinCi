"""Add the seeded rush reflection to a copy of the north pond material."""
import sys
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import lianmai_import as source
import surface_materials as g
import suibo_rays

name=source.bank.north.folder+'/M_SuiboWater'
code=suibo_rays.shader()


def one(nodes, kind, marker=None):
    found=[n for n in nodes if isinstance(n,kind) and
           (marker is None or marker in n.get_editor_property('code'))]
    assert len(found)==1,(kind,marker,len(found))
    return found[0]


def pins(mat):
    nodes=g.mel.get_material_expressions(mat)
    custom=u.MaterialExpressionCustom
    light=one(nodes,custom,'float3 reflected=Image.rgb;')
    plants=[n for n in nodes if isinstance(n,u.MaterialExpressionScalarParameter)
            and str(n.get_editor_property('parameter_name'))=='Reeds']
    assert len(plants)==1
    return light,dict(P=one(nodes,u.MaterialExpressionWorldPosition),
                      R=one(nodes,custom,'float3 r=reflect(-Eye,slope);'),
                      Wave=one(nodes,custom,'float pixel=max(length(ddx(P.xy))'),
                      Sec=one(nodes,u.MaterialExpressionTime),
                      Behind=one(nodes,custom,'float3 c=Sky.rgb;'),Plants=plants[0])


if not g.al.does_asset_exist(name):
    assert '-jincisuiboapply' in u.SystemLibrary.get_command_line().lower().split()
    pins(source.mat)
    g.mat=g.al.duplicate_asset(source.name,name)
    assert g.mat and g.mat!=source.mat
    light,inputs=pins(g.mat)
    mirror=g.code('North bank stems and seed heads',code,-770,-850,**inputs)
    g.wire(mirror,light,'Image')
    assert g.al.save_loaded_asset(g.mat,False)

mat=u.load_asset(name)
assert mat and mat!=source.mat and not mat.get_editor_property('tangent_space_normal')
light,inputs=pins(mat)
nodes=g.mel.get_material_expressions(mat)
mirror=one(nodes,u.MaterialExpressionCustom,code)
assert mirror in g.mel.get_inputs_for_material_expression(mat,light)
assert set(g.mel.get_inputs_for_material_expression(mat,mirror))==set(inputs.values())
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert sorted(codes)==sorted(source.codes+[code])
textures=[n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureObject)]
assert sorted(t.get_path_name() for t in textures)==sorted(t.get_path_name() for t in source.textures)
u.log('JC_SUIBO_ASSET stems=9 custom=1 atlas=2048x512')
