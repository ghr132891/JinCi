"""Import only the missing mask and a copy of Shilu. Verify both on readback."""
from pathlib import Path
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
apply = '-jincijieyinapply' in u.SystemLibrary.get_command_line().lower().split()
folder = '/Game/Jieyin'
mask = folder+'/T_JieyinGround'
target = folder+'/M_JieyinCourt'
if apply and not lib.does_asset_exist(mask):
    task = u.AssetImportTask()
    # Explicit factory keeps the source path relative to the package and
    # avoids storing the editor machine's absolute Interchange node name.
    task.set_editor_property('factory', u.TextureFactory())
    task.set_editor_property('filename', str(root/'Saved/Jieyin/Source/T_JieyinGround.png'))
    task.set_editor_property('destination_path', folder)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', False)
    task.set_editor_property('save', False)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = u.load_asset(mask)
    tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb', False)
    for axis in ('address_x', 'address_y'):
        tex.set_editor_property(axis, u.TextureAddress.TA_CLAMP)
    assert lib.save_loaded_asset(tex, False)
tex = u.load_asset(mask)
assert tex and not tex.get_editor_property('srgb')
assert tex.blueprint_get_size_x() == tex.blueprint_get_size_y() == 2048
assert tex.get_editor_property('compression_settings') == u.TextureCompressionSettings.TC_MASKS
assert all(tex.get_editor_property(k) == u.TextureAddress.TA_CLAMP for k in ('address_x','address_y'))


def samples(obj):
    return [n for n in mel.get_material_expressions(obj)
            if isinstance(n,u.MaterialExpressionTextureSample) and n.get_editor_property('texture')]


def paths(obj):
    return sorted(n.get_editor_property('texture').get_path_name() for n in samples(obj))


path = '/Game/Shilu/M_ShiluCourt'
source = u.load_asset(path)
old = '/Game/Taigen/T_TaigenGround.T_TaigenGround'
assert source and len(samples(source)) == 4 and paths(source).count(old) == 1
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(path, target) if fresh else u.load_asset(target)
assert mat and mat != source and mat.get_editor_property('used_with_instanced_static_meshes')
if fresh:
    node, = [n for n in samples(mat) if n.get_editor_property('texture').get_path_name() == old]
    node.set_editor_property('texture', tex)
    assert lib.save_loaded_asset(mat, False)
assert paths(mat) == sorted(tex.get_path_name() if v == old else v for v in paths(source))
assert mel.get_num_material_expressions(mat) == mel.get_num_material_expressions(source)
u.log(f'JC_JIEYIN_ASSET fresh={int(fresh)} textures=4 mask=2048 material={mat.get_name()}')
