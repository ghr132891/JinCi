"""Duplicate only the three materials whose projections depend on the moved trees."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

apply='-jincitaigenapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Taigen'
mask=folder+'/T_TaigenGround'
if apply and not g.al.does_asset_exist(mask):
    task=u.AssetImportTask()
    for k,v in dict(filename=str(root/'Saved/Taigen/T_TaigenGround.png'),destination_path=folder,
                    automated=True,replace_existing=False,save=False).items():
        task.set_editor_property(k,v)
    g.tools.import_asset_tasks([task])
    tex=u.load_asset(mask)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',False)
    for axis in ('address_x','address_y'):
        tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(tex,False)
tex=u.load_asset(mask)
assert tex and not tex.get_editor_property('srgb') and tex.blueprint_get_size_x()==2048
assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS

for source,label,shift in [('Qingjie','QingjieCourt',''),
                           ('Suhen','SuhenWater','if (id==1.) root.x=-26027.;'),
                           ('Hanfang','HanfangWater','if (id==9.) root.x=-10080.;')]:
    name='M_'+label
    path=folder+'/'+name
    create=apply and not g.al.does_asset_exist(path)
    if create:
        mat=g.al.duplicate_asset('/Game/'+source+'/'+name,path)
        assert mat and mat.get_path_name().startswith(folder+'/')
    else:
        mat=u.load_asset(path)
    assert mat
    hits=0
    for node in g.mel.get_material_expressions(mat):
        if shift and isinstance(node,u.MaterialExpressionCustom):
            text=node.get_editor_property('code')
            needle='float scale=.69+.06*fmod(3.*id,7.);'
            if needle in text:
                if create:
                    node.set_editor_property('code',text.replace(needle,shift+'\n    '+needle))
                assert shift in node.get_editor_property('code')
                hits+=1
        elif not shift and isinstance(node,u.MaterialExpressionTextureSample):
            t=node.get_editor_property('texture')
            if create and t and t.get_name()=='T_QingjieGround':
                node.set_editor_property('texture',tex)
            if node.get_editor_property('texture')==tex:
                hits+=1
    assert hits==1,(label,hits)
    if create:
        assert g.al.save_loaded_asset(mat,False)
    u.log(f'JC_TAIGEN_ANCHOR path={path} apply={int(apply)}')
