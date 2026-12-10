# Makes the NavMesh pass through the 1.2 m interior doors (smaller agent radius, finer cells),
# moves the kitchen wardrobe away from the walls, then rebuilds navigation and saves.
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.RecastNavMesh):
        for prop, val in [("agent_radius", 20.0), ("cell_size", 8.0)]:
            try:
                a.set_editor_property(prop, val); out.append(f"{prop}={val}")
            except Exception as e:
                out.append(f"{prop} err {e}")
    if a.get_actor_label() == "Wardrobe_Kitchen":
        # against the north wall (y=1200), front (-Y) facing into the kitchen
        a.set_actor_location(unreal.Vector(1000, 1150, 0), False, False)
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-90), False)
        o, ext = a.get_actor_bounds(False)
        if o.y + ext.y > 1185:
            a.set_actor_location(a.get_actor_location() - unreal.Vector(0, o.y + ext.y - 1185, 0), False, False)
        if abs(o.x - 1000) > 1:
            a.set_actor_location(a.get_actor_location() - unreal.Vector(o.x - 1000, 0, 0), False, False)
        o, ext = a.get_actor_bounds(False)
        out.append(f"wardrobe bounds {o} {ext} rot={a.get_actor_rotation()}")
    if a.get_class().get_name() == 'BP_Enemy_C':
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=180), False)
        out.append(f'enemy rot {a.get_actor_rotation()}')
unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "RebuildNavigation")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
open(unreal.Paths.project_saved_dir() + "fixnav.txt", "w").write("\n".join(out))
