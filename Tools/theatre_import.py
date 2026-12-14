"""Import missing articulated figures only with -JinCiTheatreApply."""
from pathlib import Path
import sys
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jincitheatreapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture

src=root/'Saved/Theatre/mesh'
folder='/Game/Theatre'
names=['Theatre'+x for x in ('Body','Mask','Hand','Left','Pin','Nail','Votive')]
info=sculpture_manifest(src,folder,names,apply)
# Shared shading with the existing drum weight and armature. The masks
# and pennants carry local chips, relief, rust, ink and faded hems in Col.
channels={'Carving':'M_AgedElm','Lacquer':'M_CrazedGesso','Bronze':'M_ExcavatedBronze','Silk':'M_FadedVotive'}
mats={key:u.EditorAssetLibrary.load_asset('/Game/Loom/'+name) for key,name in channels.items()}
for key,mat in mats.items():
    assert mat and mat.get_editor_property('used_with_instanced_static_meshes'),key
    assert mat.get_editor_property('two_sided')==(key=='Silk'),key
check_sculpture(src,folder,names,mats,info,apply,'JC_THEATRE')
u.log('JC_THEATRE_OK apply=%d'%int(apply))
