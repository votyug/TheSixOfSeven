# Places Anton's wardrobe (hiding spot) in the kitchen of L_House.
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cls = unreal.BlueprintEditorLibrary.generated_class(unreal.load_asset("/Game/Anton/Blueprints/BP_Wardrobe"))
if not [a for a in eas.get_all_level_actors() if a.get_class() == cls]:
    w = eas.spawn_actor_from_class(cls, unreal.Vector(1500, 1120, 0), unreal.Rotator(0, -90, 0))
    w.set_actor_label("Wardrobe_Kitchen"); w.set_folder_path("Props")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
