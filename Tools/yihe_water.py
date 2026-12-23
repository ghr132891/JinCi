"""Yihe fish pond. Use -JinCiDetail -script=".../Tools/yihe_water.py".

Add -JinCiYiheApply to import missing assets. Without it, read back only.
The shore elevations come from the bank export. The contact map is built
from the same mesh generator as the floating display, in UE centimetres.
"""
from math import ceil, floor, sqrt
from pathlib import Path
from struct import pack
import sys
from types import SimpleNamespace
from zlib import compress, crc32


FOLDER = '/Game/Yihe'
SIZE = 2048


class _Sheets:
    """Union of laminae and petals at three samples per axis per texel."""
    def __init__(self):
        self.coverage = {}

    def leaf(self, verts, faces, colors):
        # Leaf centres sit at +0.29, the open sepals start above +1 and
        # the bud sits high on its stalk. Keep buds green in the reflection.
        pink = 255 if 1. < verts[0][2] < 5. else 0
        scale = 3*SIZE/6000.
        xy = [((x+3000)*scale-1.5,(y+3000)*scale-1.5) for x,y,z in verts]
        for face in faces:
            x,y = xy[face[0]]
            for n in range(2,len(face)):
                a,b = xy[face[n-1]]
                c,d = xy[face[n]]
                det = (a-x)*(d-y)-(b-y)*(c-x)
                if abs(det)<1.e-8:
                    continue
                for j in range(ceil(min(y,b,d)),floor(max(y,b,d))+1):
                    for i in range(ceil(min(x,a,c)),floor(max(x,a,c))+1):
                        u = ((i-x)*(d-y)-(j-y)*(c-x))/det
                        v = ((j-y)*(a-x)-(i-x)*(b-y))/det
                        if u>=0. and v>=0. and u+v<=1.:
                            self.coverage[i,j] = pink

    # Sub-texel filaments and stems do not define the outer contour.
    def tube(self,*args,**kwargs):
        pass

    def ell(self,*args,**kwargs):
        pass


def _contact():
    """Sparse signed distances. R,G outward gradient, B petals, A distance."""
    import yihe_lilies
    sheets = _Sheets()
    yihe_lilies.build(sheets)
    inside = sheets.coverage
    # Only search within 24 cm of an exposed edge, not between overlapping
    # petals. Distances refer to pixel centres, including the half-step out.
    scale = 6000./SIZE
    nearest = {}
    for (i,j),pink in inside.items():
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
            if (i+dx,j+dy) in inside:
                continue
            x,y = (i+.5*dx)/3.,(j+.5*dy)/3.
            for v in range(round(y)-8,round(y)+9):
                yy = (v-y)**2
                for u in range(round(x)-8,round(x)+9):
                    dsq = (u-x)**2+yy
                    if dsq<nearest.get((u,v),(68.,0))[0]:
                        nearest[u,v] = dsq,pink
    sdf = {(i,j):sqrt(dsq)*scale*(-1. if (3*i,3*j) in inside else 1.)
           for (i,j),(dsq,pink) in nearest.items()}
    assert sdf and any(pink for _,pink in nearest.values())
    assert all((i//3,j//3) in sdf for i,j in inside)
    rows = bytearray((b'\x00'+bytes((128,128,0,0))*SIZE)*SIZE)
    for (i,j),d in sdf.items():
        assert 0<=i<SIZE and 0<=j<SIZE
        gx = (sdf.get((i+1,j),24.)-sdf.get((i-1,j),24.))/(2.*scale)
        gy = (sdf.get((i,j+1),24.)-sdf.get((i,j-1),24.))/(2.*scale)
        pixel = (.5+.5*gx,.5+.5*gy,nearest[i,j][1]/255.,(24.-d)/32.)
        k = j*(4*SIZE+1)+1+4*i
        rows[k:k+4] = bytes(round(255*max(0.,min(1.,c))) for c in pixel)

    def chunk(tag,data):
        return pack('>I',len(data))+tag+data+pack('>I',crc32(tag+data))
    return (bytes.fromhex('89504e470d0a1a0a')
            +chunk(b'IHDR',pack('>IIBBBBB',SIZE,SIZE,8,6,0,0,0))
            +chunk(b'IDAT',compress(rows,6))+chunk(b'IEND',b''))


# The field moves with the surface in Court.cpp. A narrow meniscus follows
# the actual clefts. Fade short waves before their spacing becomes subpixel.
_CONTACT = """
[branch] if(Cover<.01) return float4(0.,0.,0.,0.);
float distanceCm=24.-32.*Cover;
float afloat=smoothstep(-714.,-668.,P.z);
float shade=(.64-.19*Field.b)*(1.-smoothstep(-7.,9.,distanceCm));
float film=1.-smoothstep(.1,3.6,abs(distanceCm-.6));
float spread=1.-smoothstep(1.,22.,abs(distanceCm));
float ripple=sin(.53*distanceCm-2.63*Sec+.039*P.x-.023*P.y);
float2 bend=(2.*Field.rg-1.)*(.027*film+.015*ripple*spread);
return afloat*float4(shade,film*(.57+.33*ripple),bend);
"""

_SLOPE = """slope=slope*(1.-.6*Leaf.r)+nearField*Leaf.zw;
"""

_REFLECTED = """
float silhouette=smoothstep(.57,.91,Cover)*smoothstep(-714.,-668.,P.z);
return float3(silhouette,Field.b,0.);
"""

_UNDERSIDE = """float underside=Under.r*(1.-Leaf.r)*smoothstep(.025,.53,grazing);
float3 undersideRGB=lerp(float3(.115,.175,.053),float3(.53,.301,.197),Under.g);
image=lerp(image,undersideRGB,.84*underside);
"""

# Mirror the actual 33, 36 and 44 cm projections of the ashlar courses
# in tingying_shore._wall. Use the reflected height to find the course
# even after the water has dropped several metres below the coping.
_EXTENT = """float2 capReach=max(0.,2956.-sign(R.xy)*P.xy)/max(abs(R.xy),.0001);
float capZ=P.z+min(capReach.x,capReach.y)*R.z;
float extent=2967.-3.*smoothstep(21.,34.,capZ)-8.*smoothstep(90.,103.,capZ);"""
_TOE = "float toe=33.+3.*smoothstep(21.,34.,P.z)+8.*smoothstep(90.,103.,P.z);"

_BACKWASH = _TOE + """
float2 gap=max(0.,3000.-abs(P.xy));
float bank=min(gap.x,gap.y);
float2 margin=max(0.,gap-toe);
float2 shelter=1.-smoothstep(0.,207.,margin);
float fringe=max(shelter.x,shelter.y);
[branch] if(fringe>0.)
{
    float2 along=.026*P.yx*sign(P.xy);
    float2 lap=sin(.115*margin-1.82*Sec+along);
    float2 back=sin(.204*margin+2.39*Sec-.59*along);
    float2 curl=1.-smoothstep(.15,3.15,margin);
    slope-=sign(P.xy)*shelter*(.011*lap+.006*back+.024*curl);
}
"""

_SHELL = """
float lod=clamp(log2(max(1.,Wave.w)*.25),.47,3.1);
float4 sill=Texture2DSampleLevel(Bank,BankSampler,Coord.xy,lod);
float wall=1.-smoothstep(141.,152.,Coord.z);
float3 rgb=lerp(float3(.044,.059,.051),sill.rgb,sill.a);
float alpha=max(wall,sill.a)*(1.-smoothstep(370.,398.,Coord.z));
// Match the rising wet edge and older high-water stain on the stone.
float weather=sin(.032*Coord.w+.042*Coord.z)+.62*cos(.063*Coord.w-.011*Coord.z);
float fresh=1.-smoothstep(.2,12.,Coord.z-P.z+2.1*weather);
float soaked=1.-smoothstep(92.,150.,Coord.z+4.*weather);
float moss=soaked*smoothstep(-.45,1.19,weather);
rgb*=lerp(float3(.89,.98,.94),float3(.43,.71,.38),moss);
return float4(rgb*(1.-.4*fresh-.12*soaked),alpha);
"""

_RIM = _TOE + """
float seam=1.-smoothstep(.3,4.6,abs(Wash.w-toe-1.5-13.*(Wave.x+Wave.y)));
float rim=Leaf.g*(.008+.021*bright)*(1.-smoothstep(1.,5.,Wave.w));
"""

_TIDE = SimpleNamespace(contact=_CONTACT,slope=_SLOPE,reflected=_REFLECTED,
                        underside=_UNDERSIDE,extent=_EXTENT,backwash=_BACKWASH,
                        shell=_SHELL,rim=_RIM)


def _texture(graph, name, apply, mask=False, folder=FOLDER):
    import unreal as u
    path = folder+'/'+name
    if not graph.al.does_asset_exist(path):
        assert apply, path
        file = graph.root/'Saved'/folder.rsplit('/',1)[-1]/'mesh'/(name+'.png')
        if mask and not file.exists():
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_bytes(_contact())
        with file.open('rb') as src:
            assert src.read(26)==(bytes.fromhex('89504e470d0a1a0a0000000d49484452')
                                  +pack('>IIBB',SIZE,SIZE if mask else 1024,8,6)), file
        task = u.AssetImportTask()
        if folder == '/Game/Puzhao':
            # Interchange embeds an absolute machine path in the factory node.
            task.set_editor_property('factory', u.TextureFactory())
        for k,v in dict(filename=str(file),destination_path=folder,automated=True,
                        save=False,replace_existing=False).items():
            task.set_editor_property(k,v)
        graph.tools.import_asset_tasks([task])
        tex = task.get_objects()[0]
        if mask:
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property('srgb',not mask)
        for axis in ('address_x','address_y'):
            tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        assert graph.al.save_loaded_asset(tex,False)
    tex = u.load_asset(path)
    assert isinstance(tex,u.Texture2D) and tex.get_editor_property('srgb')!=mask, path
    if mask:
        assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
    assert all(tex.get_editor_property(k)==u.TextureAddress.TA_CLAMP for k in ('address_x','address_y'))
    return tex


def make_water(apply=False, *, folder=FOLDER, name='YiheWater', tide=_TIDE, shore='Yihe'):
    import unreal as u
    sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
    import surface_materials as graph
    import qingbo_water

    bank_name = 'T_'+shore+'Shore'
    edge = _texture(graph,bank_name,apply,folder='/Game/'+shore)
    pad = _texture(graph,'T_YiheContact',apply,mask=True)
    path = folder+'/M_'+name
    if not graph.al.does_asset_exist(path):
        assert apply, path
        previous = graph.M, graph.folder, getattr(graph,'mat',None)
        try:
            graph.M, graph.folder = folder, '/Game/Courtyard'
            graph.start(name)
            graph.mat.set_editor_property('two_sided',False)
            graph.mat.set_editor_property('tangent_space_normal',False)
            qingbo_water._pond(edge,pad,tide=tide)
            graph.finish()
        finally:
            graph.M, graph.folder, graph.mat = previous
    mat = u.load_asset(path)
    assert isinstance(mat,u.Material)
    assert not mat.get_editor_property('two_sided')
    assert not mat.get_editor_property('tangent_space_normal')
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
    nodes = graph.mel.get_material_expressions(mat)
    textures = {n.get_editor_property('texture').get_name() for n in nodes
                if isinstance(n,(u.MaterialExpressionTextureObject,u.MaterialExpressionTextureSample))}
    expected={bank_name,'T_YiheContact','T_Spring_N','T_Court'}
    if hasattr(tide,'wash_inputs'): expected.add('T_XilanAshlar')
    assert expected==textures,textures
    sources = [n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
    for marker in ('distanceCm','capZ','undersideRGB','soaked'):
        assert any(marker in code for code in sources), marker
    u.log('JC_%s_WATER apply=%d mat=%s reflection=%s pad=%s' %
          (folder.rsplit('/',1)[-1].upper(),apply,mat.get_path_name(),edge.get_path_name(),pad.get_path_name()))
    return mat


if __name__=='__main__':
    import unreal as u
    make_water('-jinciyiheapply' in u.SystemLibrary.get_command_line().lower())
