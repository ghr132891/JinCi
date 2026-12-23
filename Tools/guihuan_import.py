"""Build separate, distance-scaled walk meshes. Originals remain on the detail map."""
import unreal as u

args = u.SystemLibrary.get_command_line().lower().split()
edition = 'Taimu' if '-jincitaimu' in args else 'Jinglang' if '-jincijinglang' in args else 'Guihuan'
apply = f'-jinci{edition.lower()}apply' in args
lib = u.EditorAssetLibrary
ed = u.get_default_object(u.StaticMeshEditorSubsystem)
specs = (
    ('Arch', 'Arch', (.32, .145), (.47, .17)),
    ('Stele', 'Stele', (.36, .16), (.54, .22)),
) if edition == 'Taimu' else (
    ('Eaves', 'ShengMu_Eaves', (.47, .30), (.52, .28)),
    ('Gallery', 'North_Gallery', (.48, .25), (.56, .32)),
) if edition == 'Jinglang' else (
    ('North', 'North_Pavilion', (.49, .23), (.35, .12)),
    ('South', 'South_Pavilion', (.49, .23), (.35, .12)),
    ('Roof', 'XianDian_Roof', (.46, .24), (.55, .35)),
    ('Lights', 'Shades', (.32, .15), (.62, .38)),
)


def build(label, original, sizes, ratios):
    path = f'/Game/{edition}/SM_{edition}{label}'
    source_path = ('/Game/Grotto/SM_' if edition == 'Taimu' else '/Game/Detail/Geometry/SM_') + original
    source = u.load_asset(source_path)
    assert source and ed.get_lod_count(source) == 1, source_path
    if edition == 'Taimu':
        u.log(f'JC_TAIMU_SOURCE name={label} materials={len(source.static_materials)}')
    fresh = not lib.does_asset_exist(path)
    if fresh:
        assert apply, path
        mesh = lib.duplicate_asset(source_path, path)
        assert mesh and mesh != source
        cfg = u.StaticMeshReductionOptions()
        cfg.set_editor_property('auto_compute_lod_screen_size', False)
        rows = []
        for threshold, ratio in zip((1., *sizes), (1., *ratios)):
            row = u.StaticMeshReductionSettings()
            row.set_editor_property('percent_triangles', ratio)
            row.set_editor_property('screen_size', threshold)
            rows.append(row)
        cfg.set_editor_property('reduction_settings', rows)
        ed.set_lods(mesh, cfg)
    else:
        mesh = u.load_asset(path)
    counts = [mesh.get_num_triangles(i) for i in range(ed.get_lod_count(mesh))]
    screens = list(ed.get_lod_screen_sizes(mesh))
    sections = [mesh.get_num_sections(i) for i in range(len(counts))]
    u.log(f'JC_{edition.upper()}_LOD name={label} tris={counts} sizes={screens} sections={sections}')
    assert len(counts) == len(screens) == 3 and counts[0] == source.get_num_triangles(0)
    assert counts[0] > counts[1] > counts[2] > 500
    assert all(abs(s-t) < .001 for s, t in zip(screens, (1., *sizes)))
    assert len(mesh.static_materials) == len(source.static_materials)
    for i, slot in enumerate(mesh.static_materials):
        assert slot.material_slot_name == source.static_materials[i].material_slot_name
        assert mesh.get_material(i) == source.get_material(i)
    expected = [ed.get_lod_material_slot(source, 0, k) for k in range(source.get_num_sections(0))]
    for i, count in enumerate(sections):
        assert [ed.get_lod_material_slot(mesh, i, k) for k in range(count)] == expected
    if fresh:
        assert lib.save_loaded_asset(mesh, False)
    u.log(f'JC_{edition.upper()}_MESH ok={label} fresh={int(fresh)}')


for spec in specs:
    build(*spec)
    if '-jinciguihuansample' in args:
        break
