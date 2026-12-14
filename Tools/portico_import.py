"""Run twice. -JinCiPorticoApply authors any missing assets, no flag only verifies."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture
from atelier_materials import SWATCHES,make

apply='-jinciporticoapply' in u.SystemLibrary.get_command_line().lower()
folder='/Game/Portico'
src=root/'Saved/Portico/mesh'
names=['Portico'+s for s in ('Panels','Treads','Sill','Pulls','Screen','Lotus')]
info=sculpture_manifest(src,folder,names,apply)
SWATCHES.update({
    'M_PorticoJade':(True,0.,.44,"""
float3 p=ST*.072;
float cloud=sin(p.x+.53*cos(p.z))*cos(p.y+.52*sin(p.z+p.x));
float silk=abs(sin(2.74*p.z+5.32*p.x+1.42*p.y+1.25*cloud));
float vein=smoothstep(.86,1.,silk)*(.48+.48*cloud);
float3 jade=Dye.rgb*(.99+.069*cloud);
return float4(lerp(jade,float3(.72,.89,.67),.16*vein),.28+.065*cloud+.08*vein);
"""),
    'M_PorticoSilk':(False,0.,.295,"""
float2 p=ST.xy*38.;
float2 q=p*.27;
float curl=sin(q.x+sin(q.y))*cos(q.y+sin(q.x));
float thread=1.-smoothstep(.045,.14,abs(curl-.35));
float fade=1.-smoothstep(.29,1.04,length(fwidth(q)));
float2 weave=p*float2(11.,13.);
float yarn=sin(weave.x)*cos(weave.y)*(1.-smoothstep(.57,2.,length(fwidth(weave))));
return float4(Dye.rgb*(1.+.31*fade*thread+.053*yarn),.63-.13*thread*fade);
""")})
mats={slot:u.EditorAssetLibrary.load_asset('/Game/Yuzhao/M_YuZhao'+base)
      for slot,base in (('Wood','Wood'),('Paint','Paint'),('Stone','Stone'),('Metal','Bronze'))}
assert all(isinstance(mat,u.Material) for mat in mats.values())
mats['Jade']=make('M_PorticoJade',apply,folder=folder)
mats['Silk']=make('M_PorticoSilk',apply,folder=folder,double_sided=True)
assert mats['Silk'].get_editor_property('two_sided') and not mats['Jade'].get_editor_property('two_sided')
check_sculpture(src,folder,names,mats,info,apply,'JC_PORTICO')
u.log('JC_PORTICO import=ok')
