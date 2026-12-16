"""Build the matching idle and moving pool graphs. Preserve both Huitan stair graphs."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import huitan_import as prior
import yihe_water
import xilan

folder='/Game/Xilan'
apply='-jincixilanapply' in u.SystemLibrary.get_command_line().lower().split()
path=folder+'/T_XilanAshlar'
if not g.al.does_asset_exist(path):
    assert apply,path
    file=root/'Saved/Xilan/T_XilanAshlar.png'
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_bytes(xilan.texture_bytes())
    task=u.AssetImportTask()
    for k,v in dict(filename=str(file),destination_path=folder,automated=True,
                    save=False,replace_existing=False).items():
        task.set_editor_property(k,v)
    g.tools.import_asset_tasks([task])
    tex=task.get_objects()[0]
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('never_stream',True)
    for axis in ('address_x','address_y'):
        tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(tex,False)
tex=u.load_asset(path)
assert isinstance(tex,u.Texture2D) and not tex.get_editor_property('srgb')
assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
assert tex.get_editor_property('never_stream')
assert all(tex.get_editor_property(k)==u.TextureAddress.TA_CLAMP for k in ('address_x','address_y'))


def inputs():
    return dict(Ashlar=g.node('TextureObject',-3380,-1170,texture=tex,
                              sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS))


for label,base in [('XilanPool',prior.idle),('XilanWake',prior.wake)]:
    params=xilan.finish(base)
    params.wash_inputs=inputs
    water=yihe_water.make_water(apply,folder=folder,name=label,tide=params,shore='Taiting')
    nodes=g.mel.get_material_expressions(water)
    code=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
    for source in (params.backwash,params.shell,params.slope,params.rim):
        assert any(source in text for text in code),label
    events={str(n.get_editor_property('parameter_name')) for n in nodes
            if isinstance(n,u.MaterialExpressionVectorParameter)}
    assert events==(set(prior.tabo.names) if base is prior.wake else set())
    for pin in ('NORMAL','ROUGHNESS','EMISSIVE_COLOR','BASE_COLOR'):
        assert g.mel.get_material_property_input_node(water,getattr(u.MaterialProperty,'MP_'+pin)),pin
    u.log(f'JC_XILAN_ASSET mat={label} events={len(events)} textures=5')
u.log('JC_XILAN_ASSET ready=2 profile=1')
