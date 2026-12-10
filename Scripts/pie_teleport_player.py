# Debug: during Play, puts the player next to the enemy (inside the kitchen) to test chasing.
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
cls = unreal.load_class(None, "/Game/Volodymyr/Enemy/BP_Enemy.BP_Enemy_C")
e = unreal.GameplayStatics.get_all_actors_of_class(w, cls)[0]
loc = e.get_actor_location() + e.get_actor_forward_vector() * 250.0
loc.x = min(max(loc.x, 850.0), 1550.0); loc.y = min(max(loc.y, 750.0), 1150.0); loc.z = 101.0
p.set_actor_location(loc, False, True)
unreal.log(f"teleported player to {loc}")
