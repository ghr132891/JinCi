"""First crossing, oblique waves beyond the marked crossing and the rubbing desk."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools'))
import surface_materials as g
import piaoxing_water as prior
import suhen_water

# Keep the original leaf meniscus after this step. Add long facets only when a
# pixel spans several centimetres and the short-wave normal mips flatten out.
crossing = """
float reach=smoothstep(540.,780.,abs(P.y));
float shore=smoothstep(2.,37.,edgeDist);
float distant=smoothstep(.44,2.45,pixel);
float run=P.y-21.*Sec;
float shear=sin(.117*dx+.023*run+1.7*Broad.x);
float turn=sin(.073*dx-.032*run+.41*Sec+1.3*Broad.y);
float skew=.161*run+.034*dx+1.7*Broad.x;
float straight=sin(skew);
float crest=sin(skew+1.14*shear+1.18*turn+.127*dx);
slope.y+=.013*lerp(straight,crest,reach*distant);
float3 phase=float3(.071*run+.237*dx+.87*turn,
                    .089*run-.181*dx+.82*shear-.41*Sec,
                    .042*run-.123*dx+.89*turn+.29*Sec);
float3 ripple=cos(phase+float3(2.1*Broad.y,1.4*Fine.x,1.7*Broad.x));
float2 drift=float2(.023,.011)*ripple.x+float2(-.016,.012)*ripple.y+
             float2(-.014,.008)*ripple.z;
float lee=.77+.15*shear+.08*turn;
float resolved=1.-smoothstep(11.,38.,pixel);
slope+=drift*reach*lee*shore*distant*resolved;
"""
old_line = 'slope.y+=.013*sin(.161*(P.y-21.*Sec)+.034*dx+1.7*Broad.x);'
assert prior.wave.count(old_line) == 1
wave = prior.wave.replace(old_line, crossing)
assert prior.wake in wave


def install():
    apply = '-jincihuilanapply' in u.SystemLibrary.get_command_line().lower().split()
    source = '/Game/Piaoxing/M_PiaoxingWater'
    path = '/Game/Piaoxing/M_HuilanWater'
    codes = [n.get_editor_property('code').strip() for n in prior.custom(u.load_asset(source))]
    assert len(codes) == 14 and codes.count(prior.wave.strip()) == 1
    assert suhen_water._INK.strip() in codes
    if not g.al.does_asset_exist(path):
        assert apply
        mat = g.al.duplicate_asset(source, path)
        node, = [n for n in prior.custom(mat) if n.get_editor_property('code').strip() == prior.wave.strip()]
        node.set_editor_property('code', wave)
        assert g.al.save_loaded_asset(mat, False)
    mat = u.load_asset(path)
    codes[codes.index(prior.wave.strip())] = wave.strip()
    assert sorted(n.get_editor_property('code').strip() for n in prior.custom(mat)) == sorted(codes)
    assert 'Channel' in map(str, g.mel.get_vector_parameter_names(mat))
    assert not mat.get_editor_property('tangent_space_normal')
    u.log(f'JC_HUILAN_OK apply={int(apply)} nodes=14 edited=1')


if __name__ == '__main__':
    install()
