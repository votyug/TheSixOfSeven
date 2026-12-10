# Creates EMPTY assets for level switching + cutscene (logic is pasted/wired in Blueprints):
# GI_TheSix (Game Instance with state), BP_LevelTransition, WBP_Loading, BP_CutscenePlayer,
# map L_Garage, Level Sequence LS_Intro with a camera flight into the house.
import unreal
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LV = "/Game/Volodymyr/Level"
CS = "/Game/Volodymyr/Cutscene"
log = unreal.log

def make_bp(name, folder, parent):
    path = f"{folder}/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent)
    return tools.create_asset(name, folder, unreal.Blueprint, f)

def add_var(bp, name, tname, editable=False):
    try:
        ok = bel.add_member_variable(bp, name, bel.get_basic_type_by_name(tname))
        if editable:
            bel.set_blueprint_variable_instance_editable(bp, name, True)
        log(f"var {name}: {ok}")
    except Exception as e:
        unreal.log_warning(f"var {name}: {e}")

# --- Game Instance: keeps state between levels
gi = make_bp("GI_TheSix", LV, unreal.GameInstance)
add_var(gi, "LevelChanges", "int")
add_var(gi, "LastLevel", "string")
add_var(gi, "IntroPlayed", "bool")
bel.compile_blueprint(gi)

# --- trigger that switches level
tr = make_bp("BP_LevelTransition", LV, unreal.Actor)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(tr)
names = [str(lib.get_variable_name(lib.get_data(h))) for h in handles]
if "Trigger" not in names:
    nh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=handles[0], new_class=unreal.BoxComponent, blueprint_context=tr))
    sds.rename_subobject(nh, unreal.Text("Trigger"))
    box = lib.get_object(lib.get_data(nh))
    box.set_editor_property("box_extent", unreal.Vector(80, 150, 120))
    box.set_editor_property("hidden_in_game", False)
add_var(tr, "TargetLevel", "name", True)
bel.compile_blueprint(tr)

# --- loading screen widget (layout is made by hand in the UMG designer)
wpath = f"{LV}/WBP_Loading"
wbp = unreal.load_asset(wpath) if eal.does_asset_exist(wpath) else \
    tools.create_asset("WBP_Loading", LV, unreal.WidgetBlueprint, unreal.WidgetBlueprintFactory())

# --- cutscene player actor
cp = make_bp("BP_CutscenePlayer", CS, unreal.Actor)
bel.compile_blueprint(cp)

# --- project setting: use our Game Instance
gm = unreal.get_default_object(unreal.GameMapsSettings)
try:
    gm.set_editor_property("game_instance_class", unreal.SoftClassPath(f"{LV}/GI_TheSix.GI_TheSix_C"))
except Exception as e:
    unreal.log_warning(f"GameInstanceClass: {e}")

for a in [gi, tr, wbp, cp]:
    eal.save_loaded_asset(a)

# --- second level: garage/yard
GAR = "/Game/Maps/L_Garage"
if not eal.does_asset_exist(GAR):
    les.new_level(GAR)
    cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -50))
    floor.static_mesh_component.set_static_mesh(cube)
    floor.set_actor_scale3d(unreal.Vector(30, 30, 1)); floor.set_actor_label("Floor")
    for i, (x, y, sx, sy) in enumerate([(0, 1500, 30, 0.2), (0, -1500, 30, 0.2), (1500, 0, 0.2, 30), (-1500, 0, 0.2, 30)]):
        w = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, 150))
        w.static_mesh_component.set_static_mesh(cube)
        w.set_actor_scale3d(unreal.Vector(sx, sy, 4)); w.set_actor_label(f"Wall_{i}")
    car = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(600, 0, 60))
    car.static_mesh_component.set_static_mesh(cube)
    car.set_actor_scale3d(unreal.Vector(4.5, 2, 1.2)); car.set_actor_label("Car_Placeholder")
    eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500), unreal.Rotator(roll=0, pitch=-40, yaw=-50))
    eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 400))
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-1000, 0, 100))
    back = eas.spawn_actor_from_class(bel.generated_class(tr), unreal.Vector(-1350, 0, 120))
    back.set_editor_property("TargetLevel", "L_House"); back.set_actor_label("ToHouse")
    les.save_current_level()
    log("L_Garage created")

# --- back to the house: trigger behind the back door + cutscene
les.load_level("/Game/Maps/L_House")
labels = [a.get_actor_label() for a in eas.get_all_level_actors()]
if "ToGarage" not in labels:
    t = eas.spawn_actor_from_class(bel.generated_class(tr), unreal.Vector(1750, 600, 120))
    t.set_editor_property("TargetLevel", "L_Garage"); t.set_actor_label("ToGarage"); t.set_folder_path("Level")

seq_path = f"{CS}/LS_Intro"
if not eal.does_asset_exist(seq_path):
    seq = tools.create_asset("LS_Intro", CS, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(30, 1))
    seq.set_playback_start(0); seq.set_playback_end(150)
    cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-600, 600, 170), unreal.Rotator(0, 0, 0))
    cam.set_actor_label("IntroCamera"); cam.set_folder_path("Cutscene")
    b = seq.add_possessable(cam)
    tt = b.add_track(unreal.MovieScene3DTransformTrack)
    sec = tt.add_section(); sec.set_range(0, 150)
    ch = sec.get_all_channels()
    # x, y, z, roll, pitch, yaw ...: fly from the yard through the front door into the corridor
    for frame, x, z, yaw in [(0, -600, 170, 0), (75, 100, 160, 0), (150, 700, 150, 20)]:
        fn = unreal.FrameNumber(frame)
        ch[0].add_key(fn, x); ch[1].add_key(fn, 600.0); ch[2].add_key(fn, z); ch[5].add_key(fn, yaw)
    try:
        cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
    except Exception:
        cut = seq.add_master_track(unreal.MovieSceneCameraCutTrack)
    cs = cut.add_section(); cs.set_range(0, 150)
    try:
        bid = unreal.MovieSceneSequenceExtensions.get_portable_binding_id(seq, seq, b)
    except Exception:
        bid = seq.get_binding_id(b)
    cs.set_camera_binding_id(bid)
    eal.save_loaded_asset(seq)
    log("LS_Intro created")
if "CutscenePlayer" not in labels:
    c = eas.spawn_actor_from_class(bel.generated_class(cp), unreal.Vector(-200, 600, 100))
    c.set_actor_label("CutscenePlayer"); c.set_folder_path("Cutscene")
les.save_current_level()
log("create_level_assets.py: done")
