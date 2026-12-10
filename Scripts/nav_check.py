# Debug: checks whether the NavMesh connects the kitchen with other rooms -> Saved/nav.txt
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out = []
start = unreal.Vector(1200, 950, 100)
for name, p in [("corridor", (800, 600)), ("bedroom", (300, 950)), ("living", (300, 250)), ("storage", (1300, 250)), ("kitchen", (1000, 1000))]:
    path = unreal.NavigationSystemV1.find_path_to_location_synchronously(w, start, unreal.Vector(p[0], p[1], 100))
    pts = path.get_editor_property("path_points") if path else []
    ok = bool(path) and len(pts) > 0
    last = pts[-1] if pts else None
    out.append(f"{name}: points={len(pts)} partial={path.is_partial() if path else None} last={last}")
open(unreal.Paths.project_saved_dir() + "nav.txt", "w").write("\n".join(out))
