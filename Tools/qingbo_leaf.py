"""Qingbo ground cover. UV (-1,-1) fixes pebbles, stalks and litter."""
import sys
from pathlib import Path

import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g


def make_leaf(apply):
    folder='/Game/Qingbo'
    name='M_QingboLeaf'
    path=folder+'/'+name
    model=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
               if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat=g.tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        g.mat.set_editor_property('shading_model',model)
        g.mat.set_editor_property('two_sided',True)
        uv=g.node('TextureCoordinate',-1340,103)
        pos=g.node('WorldPosition',-1340,424)
        dye=g.node('VertexColor',-1340,-170)
        clock=g.node('Time',-1330,760)
        leaf=g.code('Blade pigment, midrib and lateral veins',"""
float2 st=UV.xy;
float side=abs(2.*st.x-1.);
float t=saturate(1.-st.y);
float fine=1.-smoothstep(.018,.16,length(fwidth(st)));
float ridge=1.-smoothstep(.012,.084,side);
float fibre=sin(49.*side+cos(8.*t))*sin(27.*side+2.*t);
float veins=pow(saturate(cos(77.*t-12.*side-2.*side*side)),10.)*(1.-side);
float3 col=Paint.rgb;
float3 p=P.xyz;
float mottling=sin(dot(p,float3(.107,.122,.093)))*cos(.181*p.y-.079*p.x);
float grit=sin(dot(p,float3(1.87,-2.48,1.63)))*cos(1.94*p.z-1.68*p.x);
float visibleFine=1.-smoothstep(.08,1.4,length(fwidth(p)));
if(st.x<0.) return col*(.96+.065*mottling+.10*grit*visibleFine);
float3 blade=col*lerp(float3(.76,.82,.86),float3(1.12,1.08,.95),smoothstep(.0,1.,t));
float margin=smoothstep(.84,1.,side);
blade*=1.+.075*mottling+.035*visibleFine*grit+fine*(.052*fibre+.104*veins);
return blade*(1.+float3(.37,.26,.16)*(ridge+.34*margin)*fine);
""",-735,-272,UV=uv,Paint=dye,P=pos)
        g.output(leaf,'BASE_COLOR')
        g.output(g.code('Transmission at young tips',"""
float leaf=step(0.,UV.x);
float back=leaf*(.23+.36*saturate(1.-UV.y));
return Tint.rgb*float3(1.22,1.03,.68)*back;
""",-317,12,UV=uv,Tint=leaf),'SUBSURFACE_COLOR')
        g.output(g.code('Cuticle',"""
return lerp(.84,.57+.13*abs(2.*UV.x-1.),step(0.,UV.x));
""",-290,225,1,UV=uv),'ROUGHNESS')
        g.scalar(.24,'SPECULAR',373)
        g.output(g.code('Gusts crossing the avenue, anchored roots',"""
float w=step(0.,UV.x)*saturate(1.-UV.y);
float phase=Seconds*1.56+dot(P.xy,float2(.017,-.014))+.008*P.z;
float wave=sin(phase)+.32*sin(phase*1.61+.022*P.y);
return float3(.66*wave,.41*wave,.14*cos(phase))*w*w;
""",-547,627,UV=uv,P=pos,Seconds=clock),'WORLD_POSITION_OFFSET')
        assert g.al.save_loaded_asset(g.mat,False)
    mat=u.load_asset(path)
    assert mat.get_editor_property('two_sided') and mat.get_editor_property('shading_model')==model
    return mat


if __name__=='__main__':
    apply='-jinciqingboapply' in u.SystemLibrary.get_command_line().lower()
    mat=make_leaf(apply)
    u.log(f'JC_QINGBO_LEAF apply={int(apply)} mat={mat.get_path_name()}')
