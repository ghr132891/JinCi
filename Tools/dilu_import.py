"""Build only missing Dilu assets. Reopen and compare graph sources on every pass."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import dilu
import surface_materials as g
import yihe_water
from taiting_import import bank_parameters
from mesh_io import import_mesh

folder = '/Game/Dilu'
apply = '-jincidiluapply' in u.SystemLibrary.get_command_line().lower().split()


def check_source(mat, source):
    assert any(source in n.get_editor_property('code')
               for n in g.mel.get_material_expressions(mat)
               if isinstance(n,u.MaterialExpressionCustom)), mat.get_path_name()


def bead():
    path = folder+'/M_DiluBead'
    if not g.al.does_asset_exist(path):
        assert apply, path
        g.M = folder
        g.start('DiluBead')
        g.mat.set_editor_property('two_sided',False)
        p = g.node('WorldPosition',-1420,-500)
        t = g.node('Time',-1420,-230)
        uv = g.node('TextureCoordinate',-1420,90)
        g.output(g.code('Gather at lip and fall',dilu.release(),-900,-340,P=p,Sec=t,UV=uv),
                 'WORLD_POSITION_OFFSET')
        eye = g.node('CameraVectorWS',-1420,350)
        n = g.node('PixelNormalWS',-1420,570)
        g.output(g.code('Sky hemisphere and inverted leaf',"""
float3 r=reflect(-Eye,N);
float rim=pow(1.-saturate(dot(Eye,N)),3.);
float sky=smoothstep(.2,.85,r.z);
float3 glint=float3(.52,.75,.96)*sky+float3(.24,.38,.27)*rim;
float focus=pow(saturate(dot(r,normalize(float3(-.53,-.45,-.73)))),12.);
float sun=pow(saturate(dot(r,normalize(float3(.55,.3,.78)))),65.);
return glint+float3(.018,.058,.046)+float3(.18,.21,.085)*smoothstep(.56,1.,-r.z)
       +float3(1.,.96,.77)*(1.14*focus+3.2*sun);
""",-900,370,Eye=eye,N=n),'EMISSIVE_COLOR')
        g.scalar(.093,'ROUGHNESS',590)
        g.scalar(.31,'SPECULAR',772)
        g.finish()
    mat = u.load_asset(path)
    check_source(mat,dilu.release())
    return mat


def install():
    tide = bank_parameters()
    tide.slope += dilu.packet()
    water = yihe_water.make_water(apply,folder=folder,name='DiluWater',tide=tide,shore='Taiting')
    check_source(water,tide.slope)
    mat = bead()
    path = folder+'/SM_Dilu'
    if not g.al.does_asset_exist(path):
        assert apply, path
        mesh = import_mesh(root/'Saved/Dilu/SM_Dilu.fbx',folder,False)
        mesh.set_material(0,mat)
        assert g.al.save_loaded_asset(mesh,False)
    mesh = u.load_asset(path)
    assert mesh.get_num_sections(0)==1 and mesh.get_material(0)==mat
    count = mesh.get_num_triangles(0)
    assert count == 1360, count
    agg = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key)
    u.log(f'JC_DILU_ASSET drops={len(dilu.impacts())} triangles={count} sections=1 collision=0')


if __name__=='__main__':
    install()
