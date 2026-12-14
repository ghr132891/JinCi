"""Persist the shader permutation required by the runtime ISMs in the halls and entrance."""
import unreal as u

paths = ['/Game/Detail/Materials/M_' + label for label in (
    'Bank', 'Boards', 'Carved', 'Coping', 'Earthen', 'Fringe', 'Gilt', 'Glaze',
    'Lacquer', 'Limestone', 'Plaster', 'Posts', 'Scroll', 'Timber')]
paths += ['/Game/Pilgrim/M_' + label for label in (
    'Pilgrim_Bronze', 'Pilgrim_Silk', 'Pilgrim_Lacquer', 'Ritual_Carving', 'Ritual_Inlay', 'Ritual_Stone')]
paths.append('/Game/Grotto/M_Grotto_Radiance')
key = 'used_with_instanced_static_meshes'
assets = u.EditorAssetLibrary
write = '-jinciwriteism' in u.SystemLibrary.get_command_line().lower()
changed = 0
for path in paths:
    material = u.load_asset(path)
    assert isinstance(material,u.Material),path
    if not material.get_editor_property(key) and write:
        material.set_editor_property(key, True)
        assert assets.save_loaded_asset(material, False),path
        changed += 1
    assert material.get_editor_property(key),path
u.log('JC_ISM checked=%d changed=%d' % (len(paths),changed))
