"""Project the two water-stage margins behind the puppet, ahead of the skyline."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import yishi_water as water
from yingling_water import install, g

# X and height are where the reflected ray crosses the bank plane (|Y|=542).
# Slope coordinates, gutters and atlas order match suiying_bake.mjs.
GRASS = """
{
    float3 ray=reflect(-Eye,normalize(float3(Wave.xy*.31,Wave.z)));
    float side=sign(ray.y);
    float2 slope=ray.xz/max(abs(ray.y),.001);
    float runToBed=542.-side*q.y;
    float2 planeHit=float2(q.x,0.)+slope*runToBed;
    float fade=(1.-smoothstep(1.75,2.12,abs(slope.x)))*(1.-smoothstep(.72,.89,slope.y));
    fade*=smoothstep(.01,.07,slope.y)*(1.-smoothstep(2.4,8.,Wave.w));
    [branch] if(fade>.001 && planeHit.y<59. && planeHit.x> -473. && planeHit.x<181.)
    {
        float2 view=clamp((slope-float2(-2.1,.08))/float2(.60,.26),0.,float2(7.,3.));
        float2 cell=min(floor(view),float2(6.,2.));
        float2 blendView=smoothstep(.11,.89,view-cell);
        // High stems share the live mesh's two wind frequencies. Keep the
        // base stationary and project the estimated drift along this ray.
        float phase=1.56*Sec+28.+.018*planeHit.x+side;
        float bend=sin(phase)+.26*sin(1.71*phase+.58);
        float3 sway=float3(.96*bend,.56*bend+.14*sin(phase*1.35),-.088*bend*bend);
        planeHit-=(sway.xz-slope*(sway.y*side))*.86*smoothstep(3.,40.,planeHit.y);
        float2 localUV=float2((480.+planeHit.x)/672.,(64.-planeHit.y)/88.);
        float2 cols=cell.x+float2(0.,1.);
        float2 u=(localUV.x+cols-4.*floor(.25*cols))*.25;
        float2 v=(localUV.y+step(0.,side)*8.+cell.y*2.+floor(.25*cols))/16.;
        float mip=clamp(log2(max(.1,Wave.w)*1.06),.10,2.);
        float3 a=Texture2DSampleLevel(Bank,BankSampler,float2(u.x,v.x),mip).rgb;
        float3 b=Texture2DSampleLevel(Bank,BankSampler,float2(u.y,v.y),mip).rgb;
        float3 c=Texture2DSampleLevel(Bank,BankSampler,float2(u.x,v.x+.125),mip).rgb;
        float3 d2=Texture2DSampleLevel(Bank,BankSampler,float2(u.y,v.y+.125),mip).rgb;
        float3 mask=lerp(lerp(a,b,blendView.x),lerp(c,d2,blendView.x),blendView.y);
        float cover=saturate(mask.r+mask.g);
        float value=saturate(mask.b/max(.01,cover));
        // As on the two-sided blades, the lit tips are more translucent.
        float backlight=smoothstep(5.,31.,planeHit.y);
        float3 leaf=float3(.013,.026,.005)+value*float3(.124,.214,.036)
                    +backlight*float3(.049,.075,.009);
        float3 grain=float3(.64,.455,.098)*(.54+.46*value);
        float3 plant=lerp(leaf,grain,saturate(mask.g/max(.01,cover)));
        env=lerp(env,plant,fade*saturate(1.65*cover));
    }
}
"""
anchor="float3 n=normalize(cross(PaperY,PaperZ));"
assert water.DOME.count(anchor)==1
DOME=water.DOME.replace(anchor,GRASS+anchor)
folder='/Game/Suiying'


def atlas(apply):
    path=folder+'/T_SuiyingBank'
    if not g.al.does_asset_exist(path):
        src=root/'Saved/Suiying/T_SuiyingBank.png'
        assert apply and src.is_file()
        task=u.AssetImportTask()
        for k,v in dict(filename=str(src),destination_path=folder,automated=True,
                        replace_existing=False,save=False).items():
            task.set_editor_property(k,v)
        g.tools.import_asset_tasks([task])
        tex=task.get_objects()[0]
        tex.set_editor_property('srgb',False)
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        for axis in ('address_x','address_y'):
            tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        assert g.al.save_loaded_asset(tex,False)
    bank=u.load_asset(path)
    assert isinstance(bank,u.Texture2D) and not bank.get_editor_property('srgb')
    assert bank.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
    assert (bank.blueprint_get_size_x(),bank.blueprint_get_size_y())==(4096,2048)
    return bank


if __name__=='__main__':
    apply='-jincisuiyingapply' in u.SystemLibrary.get_command_line().lower().split()
    bank=atlas(apply)
    path=folder+'/M_SuiyingWater'
    if apply and g.al.does_asset_exist(path):
        # Only update the bank expression on an explicit reimport.
        mat=u.load_asset(path)
        nodes=[n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)
               and n.get_editor_property('description')=='Theatre and courtyard']
        assert len(nodes)==1 and 'BankSampler' in nodes[0].get_editor_property('code')
        nodes[0].set_editor_property('code',DOME)
        assert g.al.save_loaded_asset(mat,False)
    install(apply,folder=folder,label='SuiyingWater',bank=bank,wave=water.pool.WAVE,
            bed=water.BED,dome=DOME,lesson=True,ray=water.RAY,animated_bed=True)
