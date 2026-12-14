"""UE 5.9 Python commandlet. Build a fresh map only; keep hand edits safe."""
import unreal as u
from math import atan2, degrees, hypot, cos, sin, pi

MAP = '/Game/Maps/L_FishPond'
if u.EditorAssetLibrary.does_asset_exist(MAP):
    raise RuntimeError('Map already exists. Choose a new MAP name to rebuild.')
world = u.EditorLoadingAndSavingUtils.new_blank_map(False)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assets = u.AssetToolsHelpers.get_asset_tools()
mel = u.MaterialEditingLibrary
mesh = {n: u.load_asset('/Engine/BasicShapes/'+n) for n in ['Cube','Cylinder','Sphere']}
parent = u.load_asset('/Engine/BasicShapes/BasicShapeMaterial')
palette = dict(Stone=(.62,.65,.61), Jade=(.075,.22,.22), Tile=(.105,.175,.21),
               Chalk=(.84,.81,.69), Water=(.012,.046,.065), Clay=(.46,.155,.085),
               Gold=(1,.48,.07), Wind=(.04,.91,.82), Silt=(.16,.235,.23),
               Red=(.8,.095,.045), Ink=(.035,.065,.095), Wood=(.44,.30,.18))
materials = {}
for key, rgb in palette.items():
    name = 'MI_'+key
    path = '/Game/Blockout/'+name
    if u.EditorAssetLibrary.does_asset_exist(path):
        m = u.load_asset(path)
    else:
        m = assets.create_asset(name, '/Game/Blockout', u.MaterialInstanceConstant,
                                u.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(m, parent)
        assert mel.set_material_instance_vector_parameter_value(m,'Color',u.LinearColor(*rgb,1))
        mel.update_material_instance(m)
        assert u.EditorAssetLibrary.save_loaded_asset(m)
    materials[key] = m

V = u.Vector
R = u.Rotator
counter = 0
group = '00_World'

def spawn(cls, label, xyz, rot=None, tag=None):
    a = actors.spawn_actor_from_class(cls, V(*xyz), rot or R())
    a.set_actor_label(label)
    a.set_folder_path(group)
    if tag:
        a.set_editor_property('tags', [u.Name(tag)])
    return a

def block(label,x,y,z,w,d,h,mat='Stone', *, shape='Cube', tag=None, rot=None, solid=True):
    global counter
    counter += 1
    a = spawn(u.StaticMeshActor, label+'_%03d'%counter, (x,y,z), rot, tag)
    c = a.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE if tag else u.ComponentMobility.STATIC)
    c.set_static_mesh(mesh[shape])
    c.set_material(0, materials[mat])
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    a.set_actor_scale3d(V(w/100,d/100,h/100))
    if not solid:
        c.set_cast_shadow(False)
    return a

def floor(label,x,y,top,w,d,mat='Stone',h=80,**kw):
    return block(label,x,y,top-h/2,w,d,h,mat,**kw)

def roof(label,x,y,z,w,d,rise):
    # Two sloping planes, stepped eave corners and a capped ridge.
    run = w/2
    for s in [-1,1]:
        block(label+'Slope',x+s*run/2,y,z+rise/2,hypot(run,rise),d,55,'Tile',
              rot=R(pitch=-s*degrees(atan2(rise,run))))
        block(label+'Fascia',x+s*run,y,z-14,54,d+25,45,'Clay')
        for end in [-1,1]:
            block('UpturnedEave',x+s*run,y+end*(d/2-60),z+40,70,250,36,'Tile',
                  rot=R(roll=-end*21))
    block(label+'Ridge',x,y,z+rise+30,75,d+85,60,'Jade')
    for s in [-1,1]:
        block('Finial',x,y+s*d/2,z+rise+86,75,70,120,'Gold')

def post(x,y,base,top,r=55):
    block('Column',x,y,(base+top)/2,r,r,top-base,'Clay',shape='Cylinder')
    floor('Plinth',x,y,base+50,r*1.6,r*1.6,'Chalk',50)
    floor('Capital',x,y,top,r*2,r*2,'Wood',55)

def marker(name,x,y,z,kind,tag=None):
    floor(name,x,y,z+6,330,330,'Ink',12,shape='Cylinder',tag=tag,solid=False)
    floor(name,x,y,z+10,290,290,kind,8,shape='Cylinder',tag=tag,solid=False)
    floor(name,x,y,z+14,248,248,'Jade',8,shape='Cylinder',tag=tag,solid=False)
    for j in range(3):
        block(name,x,y,z+80+j*64,38,38,38,kind,rot=R(pitch=45,yaw=45),tag=tag,solid=False)

def stairs(name,x,y,z,dx,dy,dz,n,width):
    for i in range(n):
        floor(name,x+dx*(i+.5),y+dy*(i+.5),z+i*dz,abs(dx) or width,abs(dy) or width,
              'Chalk' if i%4==0 else 'Stone',70)

spawn(u.PlayerStart,'Start_XianDian',(-4200,0,520))
spawn(u.CameraActor,'Overview',(-7400,-4700,5100),R(pitch=-31,yaw=33))
spawn(u.CameraActor,'WaterComparison',(-3650,-1120,2510),R(pitch=-31,yaw=17))
sun = spawn(u.DirectionalLight,'Sun',(-2000,2200,5000),R(pitch=-46,yaw=-36))
light = sun.get_component_by_class(u.DirectionalLightComponent)
light.set_mobility(u.ComponentMobility.MOVABLE)
light.set_intensity(4.2)
light.set_editor_property('atmosphere_sun_light',True)
light.set_editor_property('dynamic_shadow_distance_movable_light',15000)
spawn(u.SkyAtmosphere,'Sky',(0,0,0))
sky = spawn(u.SkyLight,'Fill',(0,0,2500)).get_component_by_class(u.SkyLightComponent)
sky.set_mobility(u.ComponentMobility.MOVABLE)
sky.set_intensity(2.1)
fill = spawn(u.DirectionalLight,'Bounce',(0,-1500,3700),R(pitch=-28,yaw=38)).get_component_by_class(u.DirectionalLightComponent)
fill.set_mobility(u.ComponentMobility.MOVABLE)
fill.set_cast_shadows(False)
fill.set_intensity(1.3)
fill.set_editor_property('atmosphere_sun_light',False)
fog = spawn(u.ExponentialHeightFog,'Haze',(0,0,-300)).get_component_by_class(u.ExponentialHeightFogComponent)
fog.set_fog_density(.014)

group = '01_Pond'
floor('Bed',0,0,-700,6000,6000,'Silt')
for s in [-1,1]:
    block('BankSeal',s*570,-3025,-345,500,50,710,'Tile')
floor('Surface',0,0,125,6000,6000,'Water',24,tag='Water',solid=False)
floor('Spine',0,0,0,6000,620,'Chalk',130)
floor('NorthArm',0,1655,0,620,2690,'Chalk',130)
floor('SouthArm',0,-655,0,620,690,'Chalk',130)
floor('Crossing',0,0,7,850,850,'Stone',24,shape='Cylinder')
for a in range(8):
    t = a*pi/4
    block('Compass',290*cos(t),290*sin(t),10,80,16,5,'Gold',rot=R(yaw=a*45),solid=False)
for i in [-2650,-1750,-850,850,1750,2650]:
    for s in [-1,1]:
        block('Pier',i,s*202,-412,115,110,580,'Jade')
        # Clear 5 m gates where the four escape stairs meet the bridge.
        center, span = {850:(800,800),1750:(1950,500),2650:(2600,800)}[abs(i)]
        center *= 1 if i>0 else -1
        floor('Curb',center,s*296,28,span,25,'Stone',35)
        floor('BridgeRail',center,s*296,85,span,20,'Jade',18)
        block('Bollard',center-span/2+20,s*296,52,35,35,104,'Stone')
        if i>0:
            block('Pier',s*202,i,-412,115,110,580,'Jade')
            floor('Curb',s*296,i,28,25,850,'Stone',35)
for s in [-1,1]:
    for j in [-1,1]:
        floor('Bank',s*4500,j*1710,150,3000,2580,'Stone',900)
    floor('Abutment',s*3300,0,-80,600,850,'Jade',640)
    floor('Bank',s*4500,0,150,1800,850,'Stone',900)
    stairs('LandingSteps',s*3000,0,0,s*50,0,30,6,840)
    floor('Apron',s*3450,0,150,300,840,'Stone',870)
    for j in [-1,1]:
        floor('OuterCourt',s*3410,j*4500,150,5180,3000,'Stone',900)
        floor('Border',s*600,j*4500,150,440,3000,'Stone',130 if j<0 else 900)
    floor('EndWall',s*5940,0,810,120,12000,'Chalk',1500)
    floor('SideWall',0,s*5940,810,12000,120,'Chalk',1500)
    floor('Coping',0,s*5940,865,12000,170,'Tile',55)
    floor('Coping',s*5940,0,865,170,12000,'Tile',55)
floor('NorthBank',0,4500,150,760,3000,'Stone',900)
stairs('NorthSteps',0,2550,0,0,75,30,6,620)
# Escape stairs from the drained pond in each quadrant.
for s in [-1,1]:
    for j in [-1,1]:
        stairs('BedSteps',s*1450,j*1810,-672,0,-j*60,28,25,470)

group='02_XianDian'
floor('Terrace',-4825,0,410,2130,1750,'Chalk',265)
stairs('TerraceSteps',-3760,0,390,40,0,-30,9,850)
for y in [-815,815]:
    for x in [-5650,-4670,-3890]:
        post(x,y,410,1210)
roof('Offering',-5090,0,1220,2450,2190,450)
# Repeating gold edges show both lips of the running jump.
for edge in [-2250,-1870]:
    floor('JumpEdge',edge,-3500,905,55,680,'Gold',8,solid=False)
# Side exit from the forward stair landing
marker('FirstWind',-3210,-910,150,'Wind')
for k in range(5):
    for side in [-1,1]:
        block('Draft',-3210,-910+side*55,380+k*96,28,140,24,'Wind',rot=R(roll=side*28),solid=False)
for i in range(3):
    block('Wayfinding',-3280,-485-155*i,154,90,44,7,'Wind',solid=False)

group='03_RoofRoute'
floor('LaunchLanding',-3300,-2840,900,950,1820,'Tile')
floor('SouthWalk',-2530,-3500,900,640,680,'Tile')
floor('SouthWalk',-640,-3500,900,2550,680,'Tile')
for y in [-3500,3500]:
    floor('Pavilion',300,y,900,1250,1160,'Chalk')
    for x in [-200,800]:
        for j in [-460,460]:
            post(x,y+j,150,1800)
    roof('Pavilion',300,y,1810,1500,1500,380)
    for x in [-2950,-2380,-1580,-780,1350,2110,2820]:
        post(x,y,150,810,85)
    if y>0:
        floor('BellWalk',-1550,y,900,2830,680,'Tile')
        block('Bell',300,y,1615,270,270,335,'Wood',shape='Cylinder')
        floor('BellRim',300,y,1470,330,330,'Gold',45,shape='Cylinder')
        roof('Belfry',300,y,2250,930,970,300)
    floor('ReturnWalk',1880,y,900,1930,660,'Tile')
marker('SouthSeal',300,-3500,900,'Gold')
marker('Winch',300,3500,900,'Gold')
floor('Retractable',300,0,900,510,6000,'Wood',65,tag='Crosswalk')
for s in [-1,1]:
    floor('SideStripe',300+s*240,0,909,20,6000,'Gold',18,tag='Crosswalk')
# Each side has an outer processional colonnade.
for s in [-1,1]:
    for x in range(-4900,5100,700):
        post(x,s*5170,150,780)
    floor('Eaves',0,s*5170,855,11100,670,'Tile',85)

group='04_ShengMu'
floor('HallFloor',4640,0,155,2420,3760,'Chalk',65)
for s in [-1,1]:
    block('GateWall',3590,s*1080,753,175,1470,1200,'Chalk')
    block('GateLeaf',3590,s*172,461,92,344,615,'Red',tag='Door')
    block('HallWall',4650,s*1840,810,2470,90,1340,'Stone')
    block('HallWall',5050,s*1030,820,90,1600,1320,'Stone')
    for y in [420,1070,1690]:
        post(3250,y*s,150,1200,94)
    for y in [440,1250]:
        post(4150,y*s,155,1330,84)
block('Lintel',3590,0,1050,170,700,600,'Tile')
block('Tablet',3430,0,930,120,560,200,'Jade')
for y in [-145,0,145]:
    block('Seal',3360,y,930,26,85,85,'Gold',rot=R(roll=45))
floor('Balcony',4350,0,1400,2800,4100,'Stone')
for y in [-1860,-1240,-620,620,1240,1860]:
    post(3170,y,1400,2020,75)
for y in [-1450,1450]:
    block('UpperWing',4550,y,1820,2090,870,840,'Chalk')
floor('MiddleBeam',4420,0,1310,3060,4430,'Clay',122)
roof('Main',4460,0,2070,3450,5020,810)
roof('Crown',4460,0,2660,2410,3980,570)
floor('Altar',4750,0,195,360,560,'Jade',40)
block('RearScreen',5050,0,820,90,530,1320,'Jade')
block('Lotus',4750,0,400,210,210,210,'Gold',shape='Sphere',solid=False)
marker('UpperWind',0,2180,0,'Wind',tag='Vent')
floor('UpperLanding',2160,2350,1400,1150,840,'Stone')
floor('UpperLink',3300,2350,1400,1150,840,'Stone')
marker('Pillar',3510,2330,1400,'Gold')
for x in [1770,2500,3480]:
    post(x,2640,-700 if x<3000 else 150,1320,100)

group='05_WaterPalace'
stairs('Descent',0,-1000,0,0,-80,-28,25,620)
floor('B1',0,-4450,-700,1640,2900,'Tile')
floor('B1Cap',0,-4450,150,760,2900,'Stone',130)
# Narrow entry widens into a buried 16 m square antechamber.
for s in [-1,1]:
    block('TunnelSide',s*565,-3650,-340,510,1300,740,'Jade')
    block('Edge',s*320,-2000,-345,40,2000,700,'Stone')
block('SealDoor',0,-3000,-350,620,80,700,'Red',tag='Door')
for y in [-2950,-3650,-4250,-5100]:
    for s in [-1,1]:
        block('Portal',s*285,y,-400,42,55,600,'Jade')
        block('Inlay',s*260,y,-400,15,56,570,'Gold',solid=False)
    block('Beam',0,y,-105,610,70,55,'Jade')
    c=spawn(u.PointLight,'Lamp',(0,y,-220)).get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_intensity(650)
    c.set_attenuation_radius(625)
    c.set_cast_shadows(False)
marker('Wedge',0,-4970,-700,'Gold')
assert u.EditorLoadingAndSavingUtils.save_map(world,MAP)
u.log('JC_MAP_SAVED %s blocks=%d' % (MAP,counter))
