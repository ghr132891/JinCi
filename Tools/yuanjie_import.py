"""Build only the far steps. Share Huitan's idle wave and bank sources."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import huitan_import as water
import qianjie_import as clear
import surface_materials as g

folder='/Game/Yuanjie'
path=folder+'/M_YuanjieSteps'
apply='-jinciyuanjieapply' in u.SystemLibrary.get_command_line().lower().split()
if not g.al.does_asset_exist(path):
    assert apply,path
    clear.configure(folder,'YuanjieSteps',water.idle,refract=False)
mat=u.load_asset(path)
sources=water.verify(mat,water.idle)
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert mat.get_editor_property('refraction_method')==u.RefractionMode.RM_NONE
assert clear.opacity in sources and clear.scatter in sources and clear.bend not in sources
assert not g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_REFRACTION)
for pin in ('NORMAL','OPACITY','EMISSIVE_COLOR','BASE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin)),pin
u.log('JC_YUANJIE_ASSET far=1 refraction=0 events=0')
