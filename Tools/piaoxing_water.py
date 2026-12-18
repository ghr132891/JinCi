"""Install a first-channel surface and wet fan leaf with the same water clock."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools'))
import surface_materials as g
import suhen_water
import chengli_water

# Centimetres from the eddy centre. Six pockets, two leaves at each pocket.
# Stay inside the same 126 cm interval so there is no wrap or respawn jump.
motion = """
float side=4.*frac(i*.5)-1.;
float phase=i*2.39996;
float pairIndex=floor(i*.5);
float t=Sec*(.61+.085*sin(phase))+phase;
float2 drift=float2(13.*sin(phase+.38)+4.7*cos(t)+1.72*sin(t*1.71),
    10.*sin(3.6*pairIndex)+side*(17.+5.*cos(phase))+
    4.75*sin(t)+1.92*cos(1.51*t));
"""

wpo = """
float i=Slot.x;
""" + motion + """
float theta=.32*sin(.82*t)+.13*cos(1.55*t);
float2 turn=float2(cos(theta),sin(theta));
float2 local=float2(dot(UV,float2(turn.x,-turn.y)),dot(UV,turn.yx));
float heave=.10+.036*cos(2.14*t)+.006*local.y*sin(2.07*t);
return float3(drift+local-UV,heave);
"""

wake = """
// Only the short strip next to the ginkgo. Use the same clock and identity
// as the leaf vertices. Fade out before reaching the adjacent eddy.
[branch] if(dx>26. && P.y>-1863. && P.y<-1107. && pixel<5.)
{
    float pocket=floor((P.y+1863.)/126.);
    float2 v=float2(dx-76.,P.y+1800.-126.*pocket);
    [unroll] for(int k=0;k<2;++k)
    {
        float i=pocket*2.+float(k);
""" + motion + """
        // The crown is wider than the petiole. Tilt the contact edge with
        // the actual fan and let small open ripples trail downstream.
        float theta=phase+.32*sin(.82*t)+.13*cos(1.55*t);
        float2 axis=float2(cos(theta),sin(theta));
        float2 across=float2(-axis.y,axis.x);
        float blade=5.9+.82*cos(phase);
        float2 delta=v-drift-axis*(.49*blade);
        float2 q=float2(dot(delta,axis),dot(delta,across))/blade;
        float breadth=.55+.42*clamp(q.x,-.48,.48);
        float2 norm=float2(q.x*2.,q.y/breadth);
        float radius=sqrt(dot(norm,norm)+.0002);
        float rim=1.-smoothstep(.025,.27+pixel*.21,abs(radius-1.));
        float2 outward=(axis*norm.x+across*norm.y)/radius;
        float2 wash=delta*float2(1.,.72);
        float r=sqrt(dot(wash,wash)+.09);
        float tail=smoothstep(1.,8.,delta.y)*smoothstep(3.,5.,r)*(1.-smoothstep(6.,13.,r));
        float chop=sin(1.57*r-3.18*Sec+phase+1.6*Broad.y);
        float pulse=.5+.5*cos(2.14*t);
        slope+=(outward*(.12*rim)+wash/r*tail*(.018+.028*pulse)*chop)*
               (1.-smoothstep(.6,3.2,pixel));
    }
}
"""
wave = suhen_water._WAVE.replace('slope*=lerp',wake+'slope*=lerp')
assert wave.count(wake)==1

pigment = """
float radius=length(UV);
float a=atan2(UV.y,UV.x+.0001);
float w=clamp(fwidth(a)*13.,.001,1.);
float silt=sin(4.12*UV.x+2.31*UV.y)*sin(6.41*UV.y-1.77*UV.x);
float fine=abs(frac(a*13.5+.5+.048*silt)-.5);
float ribs=(1.-smoothstep(.012,.057+w,fine))*.057/(.057+w);
float wet=.74+.093*sin(2.74*a+1.92*radius)+.067*silt;
return saturate(Tint.rgb*(wet+float3(.36,.45,.17)*ribs));
"""


def custom(mat):
    return [n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)]


def install():
    apply='-jincipiaoxingapply' in u.SystemLibrary.get_command_line().lower().split()
    root='/Game/Piaoxing'
    leaf=root+'/M_PiaoxingLeaf'
    water=root+'/M_PiaoxingWater'
    source='/Game/Chengli/M_ChengliWater'
    if not g.al.does_asset_exist(leaf):
        assert apply
        g.M=root
        g.start('PiaoxingLeaf')
        local=g.node('TextureCoordinate',-1550,0,coordinate_index=1)
        slot=g.node('TextureCoordinate',-1550,240,coordinate_index=2)
        clock=g.node('Time',-1550,490)
        colour=g.node('VertexColor',-1550,-360)
        g.output(g.code('Wet radiating veins',pigment,-730,-410,UV=local,Tint=colour),'BASE_COLOR')
        g.output(g.code('Sheltered eddy',wpo,-780,200,UV=local,Slot=slot,Sec=clock),'WORLD_POSITION_OFFSET')
        g.scalar(.32,'ROUGHNESS',15)
        g.scalar(.53,'SPECULAR',110)
        g.finish()
    mat=u.load_asset(leaf)
    assert mat and mat.get_editor_property('two_sided')
    assert sorted(n.get_editor_property('code').strip() for n in custom(mat))==sorted([pigment.strip(),wpo.strip()])
    for pin in ('WORLD_POSITION_OFFSET','BASE_COLOR','ROUGHNESS','SPECULAR'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
    assert len(g.mel.get_used_textures(mat))==0
    codes=[n.get_editor_property('code').strip() for n in custom(u.load_asset(source))]
    assert codes.count(suhen_water._WAVE.strip())==1 and chengli_water.bed.strip() in codes
    if not g.al.does_asset_exist(water):
        assert apply
        mat=g.al.duplicate_asset(source,water)
        node,=[n for n in custom(mat) if n.get_editor_property('code').strip()==suhen_water._WAVE.strip()]
        node.set_editor_property('code',wave)
        assert g.al.save_loaded_asset(mat,False)
    mat=u.load_asset(water)
    codes[codes.index(suhen_water._WAVE.strip())]=wave.strip()
    assert sorted(n.get_editor_property('code').strip() for n in custom(mat))==sorted(codes)
    assert 'Channel' in map(str,g.mel.get_vector_parameter_names(mat))
    assert len(codes)==14 and suhen_water._INK.strip() in codes
    u.log(f'JC_PIAOXING_OK apply={int(apply)} water=14 leaf=2 shared=1')


if __name__=='__main__':
    install()
