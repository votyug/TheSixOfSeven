# Debug: during Play, puts the player in front of the kitchen wardrobe, looking at it.
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cls = unreal.load_class(None, "/Game/Anton/Blueprints/BP_Wardrobe.BP_Wardrobe_C")
wd = unreal.GameplayStatics.get_all_actors_of_class(w, cls)[0]
o, ext = wd.get_actor_bounds(False)
p = unreal.GameplayStatics.get_player_pawn(w, 0)
target = unreal.Vector(o.x, o.y - ext.y - 90, 100)
p.set_actor_location(target, False, True)
rot = unreal.MathLibrary.find_look_at_rotation(target, o)
unreal.GameplayStatics.get_player_controller(w, 0).set_control_rotation(rot)
open(unreal.Paths.project_saved_dir() + "wardrobe.txt", "w").write(f"wardrobe={o} ext={ext} player={p.get_actor_location()} rot={rot}")
