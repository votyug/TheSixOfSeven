# Adds the PatrolKey (Blackboard Key Selector, Instance Editable) variable to BTT_FindPatrolPoint.
import unreal
bp = unreal.load_asset("/Game/Volodymyr/Enemy/BTT_FindPatrolPoint")
bel = unreal.BlueprintEditorLibrary
t = bel.get_struct_type(unreal.BlackboardKeySelector.static_struct())
ok = bel.add_member_variable(bp, "PatrolKey", t)
unreal.log(f"PatrolKey added: {ok}")
try:
    bel.set_blueprint_variable_instance_editable(bp, "PatrolKey", True)
except Exception as e:
    unreal.log_warning(f"Tick Instance Editable by hand: {e}")
bel.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
unreal.log("add_patrol_key.py: done")
