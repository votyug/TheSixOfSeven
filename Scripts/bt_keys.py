# Sets blackboard keys on BT_Enemy nodes (Move To targets, decorator, patrol task key).
import unreal
BT = "/Game/Volodymyr/Enemy/BT_Enemy"
bt = unreal.load_asset(BT)
bb = unreal.load_asset("/Game/Volodymyr/Enemy/BB_Enemy")
def sel(name):
    s = unreal.BlackboardKeySelector()
    s.set_editor_property("selected_key_name", name)
    return s
found = []
for o in unreal.ObjectIterator(unreal.BTNode):
    try:
        if not o.get_path_name().startswith(BT + "."):
            continue
    except Exception:
        continue
    nm = str(o.get_editor_property("node_name"))
    cls = o.get_class().get_name()
    found.append(f"{cls}:{nm}:{o.get_path_name()}")
    try:
        if isinstance(o, unreal.BTTask_MoveTo):
            key = "TargetActor" if "Target" in nm else "PatrolLocation"
            o.set_editor_property("blackboard_key", sel(key))
            o.set_editor_property("acceptable_radius", 80.0 if key == "TargetActor" else 50.0)
        elif isinstance(o, unreal.BTDecorator_Blackboard):
            o.set_editor_property("blackboard_key", sel("TargetActor"))
            o.set_editor_property("flow_abort_mode", unreal.BTFlowAbortMode.BOTH)
        elif "BTT_FindPatrolPoint" in cls:
            o.set_editor_property("PatrolKey", sel("PatrolLocation"))
    except Exception as e:
        unreal.log_warning(f"bt_keys: {cls} {nm}: {e}")
    try:
        k = o.get_editor_property("blackboard_key")
        unreal.log(f"bt_keys: {cls} {nm} key={k.get_editor_property('selected_key_name')}")
    except Exception:
        pass
unreal.log("bt_keys found: " + " | ".join(found))
bt.modify()
unreal.EditorAssetLibrary.save_loaded_asset(bt, only_if_is_dirty=False)
unreal.log("bt_keys.py: done")
