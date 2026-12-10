# Adds Blackboard keys to BB_Enemy and the PatrolKey variable to BTT_FindPatrolPoint.
import unreal
DIR = "/Game/Volodymyr/Enemy"
bb = unreal.load_asset(DIR + "/BB_Enemy")
try:
    existing = [str(k.get_editor_property("entry_name")) for k in bb.get_editor_property("keys")]
    unreal.log(f"BB keys before: {existing}")
except Exception as e:
    unreal.log_warning(f"read keys failed: {e}")
try:
    keys = list(bb.get_editor_property("keys"))
    names = [str(k.get_editor_property("entry_name")) for k in keys]
    if "TargetActor" not in names:
        k = unreal.BlackboardEntry()
        kt = unreal.new_object(unreal.BlackboardKeyType_Object, outer=bb)
        kt.set_editor_property("base_class", unreal.Actor)
        k.set_editor_property("entry_name", "TargetActor"); k.set_editor_property("key_type", kt); keys.append(k)
    if "PatrolLocation" not in names:
        k = unreal.BlackboardEntry()
        k.set_editor_property("entry_name", "PatrolLocation")
        k.set_editor_property("key_type", unreal.new_object(unreal.BlackboardKeyType_Vector, outer=bb)); keys.append(k)
    bb.set_editor_property("keys", keys)
    unreal.EditorAssetLibrary.save_loaded_asset(bb)
    unreal.log(f"BB keys after: {[str(k.get_editor_property('entry_name')) for k in bb.get_editor_property('keys')]}")
except Exception as e:
    unreal.log_warning(f"BB keys by hand: {e}")
bp = unreal.load_asset(DIR + "/BTT_FindPatrolPoint")
bel = unreal.BlueprintEditorLibrary
try:
    t = bel.get_struct_type(unreal.BlackboardKeySelector.static_struct())
    unreal.log(f"PatrolKey added: {bel.add_member_variable(bp, 'PatrolKey', t)}")
    try:
        bel.set_blueprint_variable_instance_editable(bp, "PatrolKey", True)
    except Exception as e:
        unreal.log_warning(f"Instance editable by hand: {e}")
    bel.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
except Exception as e:
    unreal.log_warning(f"PatrolKey failed: {e}")
unreal.log("ai_setup.py: done")
