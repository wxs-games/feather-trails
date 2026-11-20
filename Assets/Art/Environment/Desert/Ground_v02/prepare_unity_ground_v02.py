"""Create a versioned Unity sand material and assign it to level 2.

This script is idempotent and does not modify the original Desert_Sand.mat.
The level config is changed only from the old sand GUID to the new one.
"""
from pathlib import Path
import re
import uuid

here = Path(__file__).resolve().parent
assets = here.parents[3]
desert = here.parent
old_mat = desert / "Desert_Sand.mat"
old_meta = desert / "Desert_Sand.mat.meta"
new_mat = here / "Desert_Sand_v02.mat"
new_meta = here / "Desert_Sand_v02.mat.meta"
texture_meta = here / "desert_sand_tile_v02_albedo.png.meta"
texture_template = assets / "Art/Environment/Ground/env_ch01_grass_tile_v02_albedo.png.meta"
config = assets / "Scripts/Settings/Gameplay_Level2_WaveSystemConfig.asset"


def guid_of(path):
    match = re.search(r"^guid: ([0-9a-f]{32})$", path.read_text(encoding="utf-8"), re.M)
    if not match:
        raise ValueError(f"Missing GUID in {path}")
    return match.group(1)


if not texture_meta.exists():
    template = texture_template.read_text(encoding="utf-8")
    texture_meta.write_text(template.replace(guid_of(texture_template), uuid.uuid4().hex, 1),
                            encoding="utf-8")
if not new_meta.exists():
    template = old_meta.read_text(encoding="utf-8")
    new_meta.write_text(template.replace(guid_of(old_meta), uuid.uuid4().hex, 1),
                        encoding="utf-8")

texture_guid = guid_of(texture_meta)
new_guid = guid_of(new_meta)
old_guid = guid_of(old_meta)
mat_text = old_mat.read_text(encoding="utf-8")
mat_text = mat_text.replace("m_Name: Desert_Sand", "m_Name: Desert_Sand_v02", 1)
mat_text = mat_text.replace("- _MainTex:\n        m_Texture: {fileID: 0}",
                            f"- _MainTex:\n        m_Texture: {{fileID: 2800000, guid: {texture_guid}, type: 3}}", 1)
mat_text = mat_text.replace("_Color: {r: 0.76, g: 0.52, b: 0.27, a: 1}",
                            "_Color: {r: 1, g: 1, b: 1, a: 1}", 1)
new_mat.write_text(mat_text, encoding="utf-8")

config_text = config.read_text(encoding="utf-8")
if old_guid in config_text:
    config.write_text(config_text.replace(old_guid, new_guid, 1), encoding="utf-8")
elif new_guid not in config_text:
    raise ValueError("Level 2 ground material GUID differs from expected source")
print("UNITY_GROUND_READY", "texture", texture_guid, "material", new_guid)
