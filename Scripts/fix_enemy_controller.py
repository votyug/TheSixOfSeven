# Makes BP_Enemy use BP_EnemyController (class default + the enemy placed in L_House).
import unreal
bel = unreal.BlueprintEditorLibrary
enemy = unreal.load_asset("/Game/Volodymyr/Enemy/BP_Enemy")
ctrl = unreal.load_asset("/Game/Volodymyr/Enemy/BP_EnemyController")
ccls = bel.generated_class(ctrl)
ecls = bel.generated_class(enemy)
cdo = unreal.get_default_object(ecls)
cdo.set_editor_property("ai_controller_class", ccls)
cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
enemy.modify()
bel.compile_blueprint(enemy)
cdo = unreal.get_default_object(bel.generated_class(enemy))
cdo.set_editor_property("ai_controller_class", ccls)
unreal.EditorAssetLibrary.save_loaded_asset(enemy, only_if_is_dirty=False)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_class() == bel.generated_class(enemy):
        a.modify()
        a.set_editor_property("ai_controller_class", ccls)
        a.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
        unreal.log(f"fix: {a.get_name()} -> {a.get_editor_property('ai_controller_class')}")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log(f"fix_enemy_controller: CDO={unreal.get_default_object(bel.generated_class(enemy)).get_editor_property('ai_controller_class')}")
