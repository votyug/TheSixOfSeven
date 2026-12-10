# Debug: lists level-transition triggers and player position during Play -> Saved/probe2.txt
import unreal, traceback
out = []
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    out.append(f"world={w.get_name()}")
    cls = unreal.load_class(None, "/Game/Volodymyr/Level/BP_LevelTransition.BP_LevelTransition_C")
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
        box = a.get_component_by_class(unreal.BoxComponent)
        out.append(f"{a.get_actor_label() if hasattr(a,'get_actor_label') else a.get_name()} loc={a.get_actor_location()} target={a.get_editor_property('TargetLevel')} gen={box.get_editor_property('generate_overlap_events') if box else None} prof={box.get_collision_profile_name() if box else None} overl={[x.get_name() for x in a.get_overlapping_actors()]}")
    p = unreal.GameplayStatics.get_player_pawn(w, 0)
    out.append(f"player={p.get_name()} {p.get_class().get_name()} loc={p.get_actor_location()}")
    r = p.get_root_component()
    out.append(f"root={r.get_name()} gen={r.get_editor_property('generate_overlap_events')} prof={r.get_collision_profile_name()}")
    out.append(f"gi={unreal.GameplayStatics.get_game_instance(w).get_class().get_name()}")
except Exception:
    out.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir() + "probe2.txt", "w").write("\n".join(out))
