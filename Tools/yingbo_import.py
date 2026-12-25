"""Build paired open-water materials with the hall panorama."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import huitan_import as prior
import xilan
from xilan_import import inputs
import yihe_water
import yingbo

args = u.SystemLibrary.get_command_line().lower().split()
ripple = '-jincilianyingapply' in args or '-jincilianyingcheck' in args
returns = ripple or '-jincibiwenapply' in args or '-jincibiwencheck' in args
edge = returns or '-jincianboapply' in args or '-jincianbocheck' in args
western = edge or '-jincixiyiapply' in args or '-jincixiyicheck' in args
south = western or '-jincinanlanapply' in args or '-jincinanlancheck' in args
gallery = south or '-jincilangyiapply' in args or '-jincilangyicheck' in args
rush = gallery or '-jincipuzhaoapply' in args or '-jincipuzhaocheck' in args
stone = rush or '-jinciqiboapply' in args or '-jinciqibocheck' in args
west = stone or '-jincitingzhaoapply' in args or '-jincitingzhaocheck' in args
folder = '/Game/Tingzhao' if west else '/Game/Yingbo'
shore = 'Tingzhao' if west else 'Taiting'
apply = ('-jincitingzhaoapply' if west else '-jinciyingboapply') in args
if stone:
    import qibo
    folder += '/Qibo'
    apply = '-jinciqiboapply' in args
if rush:
    folder = '/Game/Puzhao'
    shore = 'Puzhao'
    apply = '-jincipuzhaoapply' in args
if gallery:
    import langyi
    folder = '/Game/Langyi'
    apply = '-jincilangyiapply' in args
if south:
    import nanlan
    folder = '/Game/Nanlan'
    apply = '-jincinanlanapply' in args
if western:
    import xiyi
    folder = '/Game/Xiyi'
    apply = '-jincixiyiapply' in args
if edge:
    import anbo
    folder = '/Game/Anbo'
    apply = '-jincianboapply' in args
if returns:
    import biwen
    folder = '/Game/Biwen'
    apply = '-jincibiwenapply' in args
if ripple:
    import lianying
    folder = '/Game/Lianying'
    apply = '-jincilianyingapply' in args
for label,base in [('YingboPool',prior.idle),('YingboWake',prior.wake)]:
    tide=yingbo.water(xilan.finish(base))
    if stone:
        tide=qibo.finish(tide)
        if rush:
            tide.rim += qibo.rush_contact
    if gallery:
        tide=langyi.finish(tide)
    if south:
        tide=nanlan.finish(tide)
    if western:
        tide=xiyi.finish(tide)
    if edge:
        tide=anbo.finish(tide)
    if returns:
        tide=biwen.finish(tide)
    if ripple:
        tide=lianying.finish(tide)
    tide.wash_inputs=inputs
    water=yihe_water.make_water(apply,folder=folder,name=label,tide=tide,shore=shore)
    assert water.get_path_name()==f'{folder}/M_{label}.M_{label}'
    nodes=g.mel.get_material_expressions(water)
    code=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
    for source in (tide.extent,tide.backwash,tide.shell,tide.slope,tide.rim,tide.diffuse,tide.arcade):
        assert sum(source in text for text in code)==1,label
    events={str(n.get_editor_property('parameter_name')) for n in nodes
            if isinstance(n,u.MaterialExpressionVectorParameter)}
    assert events==(set(prior.tabo.names) if base is prior.wake else set())
    for pin in ('NORMAL','ROUGHNESS','EMISSIVE_COLOR','BASE_COLOR'):
        assert g.mel.get_material_property_input_node(water,getattr(u.MaterialProperty,'MP_'+pin)),pin
    u.log(f'JC_YINGBO_ASSET mat={label} events={len(events)} textures=5')
if ripple:
    u.log(f'JC_LIANYING_OK shore={shore} apply={int(apply)} ready=2')
elif returns:
    u.log(f'JC_BIWEN_OK shore={shore} apply={int(apply)} ready=2')
elif edge:
    u.log(f'JC_ANBO_OK shore={shore} apply={int(apply)} ready=2')
elif western:
    u.log(f'JC_XIYI_OK shore={shore} apply={int(apply)} ready=2')
elif south:
    u.log(f'JC_NANLAN_OK shore={shore} apply={int(apply)} ready=2')
elif gallery:
    u.log(f'JC_LANGYI_OK shore={shore} apply={int(apply)} ready=2')
elif rush:
    u.log(f'JC_PUZHAO_OK shore={shore} apply={int(apply)} ready=2')
elif stone:
    u.log(f'JC_QIBO_OK shore={shore} apply={int(apply)} ready=2')
elif west:
    u.log(f'JC_TINGZHAO_OK shore={shore} apply={int(apply)} ready=2')
u.log('JC_YINGBO_OK ready=2')
