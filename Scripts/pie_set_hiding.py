# Debug: during Play, marks the player as hiding (like inside the wardrobe).
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
msg = ""
for name in ("IsHiding", "is_hiding"):
    try:
        setattr(p, name, True); msg += f"setattr {name} ok; "
        break
    except Exception as e:
        msg += f"{name}: {e}; "
try:
    msg += f"now={p.get_editor_property('IsHiding')}"
except Exception as e:
    msg += str(e)
open(unreal.Paths.project_saved_dir() + "hiding.txt", "w").write(msg)
