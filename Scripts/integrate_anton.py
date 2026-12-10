# Integration with Anton's part: GM_TheSix becomes the default GameMode for the whole project.
import unreal
out = []
gm = unreal.load_asset("/Game/Anton/Blueprints/GM_TheSix")
gmc = unreal.BlueprintEditorLibrary.generated_class(gm)
cdo = unreal.get_default_object(gmc)
out.append(f"pawn={cdo.get_editor_property('default_pawn_class')} hud={cdo.get_editor_property('hud_class')}")
pl = unreal.load_asset("/Game/Anton/Blueprints/BP_PlayerCharacter")
pcdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(pl))
try:
    out.append(f"IsHiding={pcdo.get_editor_property('IsHiding')}")
except Exception as e:
    out.append(f"IsHiding err {e}")
s = unreal.get_default_object(unreal.GameMapsSettings)
try:
    s.set_editor_property("global_default_game_mode", unreal.SoftClassPath("/Game/Anton/Blueprints/GM_TheSix.GM_TheSix_C"))
    out.append("global gm set")
except Exception as e:
    out.append(f"gm err {e}")
open(unreal.Paths.project_saved_dir() + "integrate.txt", "w").write("\n".join(out))
