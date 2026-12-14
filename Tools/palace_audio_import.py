"""Import clean, mono water-palace sounds or verify them with -JinCiCheckAudio."""
from pathlib import Path
import unreal as u

args=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportpilgrim' in args
check='-jincicheckaudio' in args
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'Saved/PalaceAudio'
folder='/Game/PalaceAudio'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
durations={'Chime':2.,'Splash':.4,'Surge':1.4,'Wheel':3.,'Clear':2.}
paths={n:folder+'/S_'+n for n in durations}

if not check:
    for name,path in paths.items():
        assert not assets.does_asset_exist(path), 'Use a clean audio target: '+path
        assert (source/('S_'+name+'.wav')).is_file()
    tasks=[]
    for name in durations:
        task=u.AssetImportTask()
        for field,value in dict(filename=str(source/('S_'+name+'.wav')),
            destination_path=folder,destination_name='S_'+name,automated=True,
            save=True,replace_existing=False).items():
            task.set_editor_property(field,value)
        if hasattr(u,'SoundFactory'):
            task.set_editor_property('factory',u.SoundFactory())
        tasks.append(task)
    tools.import_asset_tasks(tasks)

for name,path in paths.items():
    cue=u.load_asset(path)
    assert isinstance(cue,u.SoundWave), (path,cue)
    seconds=cue.get_editor_property('duration')
    count=cue.get_editor_property('num_channels')
    assert abs(seconds-durations[name])<.005 and count==1,(path,seconds,count)
    u.log('JC_CUE %s %.3f sec %d channel'%(cue.get_path_name(),seconds,count))
u.log('JC_AUDIO_VALID '+str(len(paths)))
