"""UE Python commandlet for clean generation after pigments.py and surface_mesh.py."""
from pathlib import Path
import sys
import unreal as u
tools_dir=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'
sys.path.insert(0,str(tools_dir))
import surface_import
mapname='L_JinCi_Detail' if surface_import.detail else 'L_JinCi_Surface'
assert not u.EditorAssetLibrary.does_asset_exist('/Game/Maps/'+mapname), 'Choose a clean target to protect local edits'
import surface_materials
surface_import.stage()
surface_materials.water()
surface_materials.plants()
surface_materials.solids()
import surface_map
