# Builds the greybox house map /Game/Maps/L_House from cubes.
# Run inside Unreal Editor: Output Log -> Cmd -> py "<project>/Scripts/build_house.py"
import unreal

MAP = "/Game/Maps/L_House"
TEMPLATE = "/Engine/Maps/Templates/Template_Default"  # "Basic" template
H = 300.0   # wall height, cm
T = 20.0    # wall thickness, cm
Z0 = 1.0    # house floor top (just above template floor)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level_from_template(MAP, TEMPLATE)

# remove an older run of this script
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("House"):
        eas.destroy_actor(a)

cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")

def box(name, cx, cy, cz, sx, sy, sz, folder="House/Walls"):
    a = eas.spawn_actor_from_object(cube, unreal.Vector(cx, cy, cz))
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    a.set_actor_label(name)
    a.set_folder_path(folder)
    return a

def wall_x(name, y, x1, x2, doors=()):
    """Wall along X at given Y from x1 to x2, doors = list of (start, end) gaps."""
    cuts = [x1] + [v for d in sorted(doors) for v in d] + [x2]
    for i in range(0, len(cuts), 2):
        a, b = cuts[i], cuts[i + 1]
        if b - a > 1:
            box(f"{name}_{i//2}", (a + b) / 2, y, Z0 + H / 2, b - a + T, T, H)

def wall_y(name, x, y1, y2, doors=()):
    cuts = [y1] + [v for d in sorted(doors) for v in d] + [y2]
    for i in range(0, len(cuts), 2):
        a, b = cuts[i], cuts[i + 1]
        if b - a > 1:
            box(f"{name}_{i//2}", x, (a + b) / 2, Z0 + H / 2, T, b - a + T, H)

# House 16 x 12 m. Corridor y=500..700 along X.
# North: Bedroom x0..800, Kitchen x800..1600. South: LivingRoom x0..1000, Storage x1000..1600.
box("Floor", 800, 600, Z0 - 5, 1640, 1240, 10, "House")
wall_x("Wall_South", 0, 0, 1600)
wall_x("Wall_North", 1200, 0, 1600)
wall_y("Wall_West_FrontDoor", 0, 0, 1200, [(540, 660)])
wall_y("Wall_East_BackDoor", 1600, 0, 1200, [(540, 660)])
wall_x("Wall_Corridor_S", 500, 0, 1600, [(370, 550), (1210, 1390)])  # 1.6 m doors so the NavMesh connects rooms
wall_x("Wall_Corridor_N", 700, 0, 1600, [(310, 490), (1110, 1290)])
wall_y("Wall_Living_Storage", 1000, 0, 500)
wall_y("Wall_Bedroom_Kitchen", 800, 700, 1200)
# lintels above doors (door height 220)
for nm, x, y, along_x in [("Lintel_Front", 0, 600, False), ("Lintel_Back", 1600, 600, False),
                          ("Lintel_Living", 460, 500, True), ("Lintel_Storage", 1300, 500, True),
                          ("Lintel_Bedroom", 400, 700, True), ("Lintel_Kitchen", 1200, 700, True)]:
    if along_x:
        box(nm, x, y, Z0 + 260, 180, T, 80)
    else:
        box(nm, x, y, Z0 + 260, T, 120, 80)

# Player start in the corridor near the front door
ps = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
if ps:
    p = ps[0]
else:
    p = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 0))
p.set_actor_location(unreal.Vector(150, 600, Z0 + 100), False, False)
p.set_actor_rotation(unreal.Rotator(0, 0, 0), False)  # (rotation, teleport)

# Navigation area for the enemy AI
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(800, 600, 150))
nav.set_actor_scale3d(unreal.Vector(9.0, 7.0, 2.5))
nav.set_actor_label("NavMeshBounds_House")
nav.set_folder_path("House")

# Startup / default map
gms = unreal.get_default_object(unreal.GameMapsSettings)
path = unreal.SoftObjectPath(MAP + ".L_House")
gms.set_editor_property("editor_startup_map", path)
gms.set_editor_property("game_default_map", path)

les.save_current_level()
unreal.log("build_house.py: done")
