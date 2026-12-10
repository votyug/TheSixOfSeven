# Debug: during Play, writes enemy position and blackboard values to Saved/probe.txt.
import unreal, traceback
out = []
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    out.append(f"world={w.get_name() if w else None}")
    cls = unreal.load_class(None, "/Game/Volodymyr/Enemy/BP_Enemy.BP_Enemy_C")
    for e in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
        out.append(f"loc={e.get_actor_location()}")
        c = None
        try:
            c = e.get_controller()
        except Exception as ex:
            out.append(f"ctrl err {ex}")
        out.append(f"ctrl={c.get_name() if c else None}")
        try:
            bb = c.get_editor_property('blackboard') if c else None
            out.append(f"bb={bb}")
            if bb:
                out.append(f"target={bb.get_value_as_object('TargetActor')} patrol={bb.get_value_as_vector('PatrolLocation')}")
        except Exception as ex:
            out.append(f"bb err {ex}")
        try:
            out.append(f"aicls={e.get_editor_property('ai_controller_class')} auto={e.get_editor_property('auto_possess_ai')}")
        except Exception as ex:
            out.append(f"cls err {ex}")
    nav = unreal.NavigationSystemV1.get_navigation_system(w) if hasattr(unreal,"NavigationSystemV1") else None
    out.append(f"nav={nav}")
    pc = unreal.GameplayStatics.get_player_pawn(w, 0)
    try:
        out.append(f"hiding={pc.get_editor_property('IsHiding')}")
    except Exception as ex:
        out.append(f"hid err {ex}")
    out.append(f"player={pc.get_name() if pc else None} at {pc.get_actor_location() if pc else None}")
except Exception:
    out.append(traceback.format_exc())
import time
with open(unreal.Paths.project_saved_dir() + "probe.txt", "a") as f:
    f.write(time.strftime("%H:%M:%S ") + " | ".join(out) + "\n")
