# Creates EMPTY enemy AI assets in /Game/Volodymyr/Enemy (logic is wired by hand in Blueprints)
# and places the enemy in /Game/Maps/L_House. Run: Tools -> Execute Python Script.
import unreal

DIR = "/Game/Volodymyr/Enemy"
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
log = unreal.log

def make_bp(name, parent):
    path = f"{DIR}/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent)
    return tools.create_asset(name, DIR, unreal.Blueprint, f)

# --- Blackboard with keys
bb_path = f"{DIR}/BB_Enemy"
bb = unreal.load_asset(bb_path) if eal.does_asset_exist(bb_path) else \
    tools.create_asset("BB_Enemy", DIR, unreal.BlackboardData, unreal.BlackboardDataFactory())
try:
    keys = []
    k = unreal.BlackboardEntry()
    kt = unreal.new_object(unreal.BlackboardKeyType_Object, bb)
    kt.set_editor_property("base_class", unreal.Actor)
    k.set_editor_property("entry_name", "TargetActor"); k.set_editor_property("key_type", kt); keys.append(k)
    k = unreal.BlackboardEntry()
    k.set_editor_property("entry_name", "PatrolLocation")
    k.set_editor_property("key_type", unreal.new_object(unreal.BlackboardKeyType_Vector, bb)); keys.append(k)
    bb.set_editor_property("keys", keys)
    log("BB keys added")
except Exception as e:
    unreal.log_warning(f"Add Blackboard keys by hand: {e}")

# --- Behavior Tree
bt_path = f"{DIR}/BT_Enemy"
bt = unreal.load_asset(bt_path) if eal.does_asset_exist(bt_path) else \
    tools.create_asset("BT_Enemy", DIR, unreal.BehaviorTree, unreal.BehaviorTreeFactory())
try:
    bt.set_editor_property("blackboard_asset", bb)
except Exception as e:
    unreal.log_warning(f"Set BT blackboard by hand: {e}")

# --- Blueprints
task = make_bp("BTT_FindPatrolPoint", unreal.BTTask_BlueprintBase)
ctrl = make_bp("BP_EnemyController", unreal.AIController)
enemy = make_bp("BP_Enemy", unreal.Character)

# components of BP_Enemy: visible body + PawnSensing
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(enemy)
names = [str(lib.get_variable_name(lib.get_data(h))) for h in handles]
capsule = None
for h in handles:
    obj = lib.get_object(lib.get_data(h))
    if isinstance(obj, unreal.CapsuleComponent):
        capsule = h
if "Body" not in names and capsule is not None:
    nh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=capsule, new_class=unreal.StaticMeshComponent, blueprint_context=enemy))
    sds.rename_subobject(nh, unreal.Text("Body"))
    body = lib.get_object(lib.get_data(nh))
    body.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder"))
    body.set_editor_property("relative_scale3d", unreal.Vector(0.7, 0.7, 1.8))
    body.set_collision_profile_name("NoCollision")
    # a "nose" so you can see where the enemy looks
    nh2, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=capsule, new_class=unreal.StaticMeshComponent, blueprint_context=enemy))
    sds.rename_subobject(nh2, unreal.Text("Face"))
    face = lib.get_object(lib.get_data(nh2))
    face.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Cube.Cube"))
    face.set_editor_property("relative_location", unreal.Vector(40, 0, 60))
    face.set_editor_property("relative_scale3d", unreal.Vector(0.3, 0.3, 0.2))
    face.set_collision_profile_name("NoCollision")
if "PawnSensing" not in names:
    root = handles[0]
    nh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.PawnSensingComponent, blueprint_context=enemy))
    sds.rename_subobject(nh, unreal.Text("PawnSensing"))

unreal.BlueprintEditorLibrary.compile_blueprint(enemy)
unreal.BlueprintEditorLibrary.compile_blueprint(ctrl)
unreal.BlueprintEditorLibrary.compile_blueprint(task)

# defaults of BP_Enemy
cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(enemy))
cdo.set_editor_property("ai_controller_class", unreal.BlueprintEditorLibrary.generated_class(ctrl))
cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
cdo.set_editor_property("use_controller_rotation_yaw", False)
try:
    cm = cdo.get_editor_property("character_movement")
    cm.set_editor_property("max_walk_speed", 250.0)
    cm.set_editor_property("orient_rotation_to_movement", True)
except Exception as e:
    unreal.log_warning(f"Set CharacterMovement by hand: {e}")

for a in [bb, bt, task, ctrl, enemy]:
    eal.save_loaded_asset(a)

# place the enemy in the kitchen of L_House
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/Maps/L_House")
cls = unreal.BlueprintEditorLibrary.generated_class(enemy)
if not [a for a in eas.get_all_level_actors() if a.get_class() == cls]:
    e = eas.spawn_actor_from_class(cls, unreal.Vector(1200, 950, 100), unreal.Rotator(roll=0, pitch=0, yaw=180))
    e.set_folder_path("Enemy")
les.save_current_level()
log("create_enemy_assets.py: done")
