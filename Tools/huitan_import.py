"""Generate a matched shallow, wake and still surface without replacing older editions."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import dilu
import huitan
import qianjie_import as clear
import surface_materials as g
import tabo_import as tabo
import yihe_water
from taiting_import import bank_parameters

folder='/Game/Huitan'
apply='-jincihuitanapply' in u.SystemLibrary.get_command_line().lower().split()
idle=bank_parameters()
idle.slope+=dilu.packet()
idle=huitan.recess(idle)
wake=huitan.recess(tabo.tide)

def verify(mat,tide):
    nodes=g.mel.get_material_expressions(mat)
    code=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
    for source in (tide.backwash,tide.shell,tide.slope):
        assert any(source in text for text in code),mat.get_name()
    events={str(n.get_editor_property('parameter_name')) for n in nodes
            if isinstance(n,u.MaterialExpressionVectorParameter)}
    assert events==(set(tabo.names) if tide is wake else set())
    return code

for label,params in (('HuitanPool',idle),('HuitanWake',wake)):
    water=yihe_water.make_water(apply,folder=folder,name=label,tide=params,shore='Taiting')
    verify(water,params)
path=folder+'/M_HuitanSteps'
if not g.al.does_asset_exist(path):
    assert apply,path
    clear.configure(folder,'HuitanSteps',wake)
stairs=u.load_asset(path)
sources=verify(stairs,wake)
assert stairs.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert stairs.get_editor_property('refraction_method')==u.RefractionMode.RM_PIXEL_NORMAL_OFFSET
assert all(src in sources for src in (clear.opacity,clear.bend,clear.scatter))
for pin in ('NORMAL','OPACITY','REFRACTION','EMISSIVE_COLOR','BASE_COLOR'):
    assert g.mel.get_material_property_input_node(stairs,getattr(u.MaterialProperty,'MP_'+pin)),pin
u.log('JC_HUITAN_ASSET pool=1 wake=1 steps=1 events=4')
