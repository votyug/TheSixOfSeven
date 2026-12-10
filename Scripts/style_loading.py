# Styles WBP_Loading: black full-screen Border with centered "Loading..." text.
import unreal
P = "/Game/Volodymyr/Level/WBP_Loading"
wbp = unreal.load_asset(P)
out = []
for o in unreal.ObjectIterator(unreal.Widget):
    path = o.get_path_name()
    if not path.startswith(P + ".WBP_Loading:WidgetTree"):
        continue
    out.append(path)
    if isinstance(o, unreal.Border):
        o.set_editor_property("brush_color", unreal.LinearColor(0, 0, 0, 1))
        o.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        o.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    elif isinstance(o, unreal.TextBlock):
        o.set_text("Loading...")
        f = o.get_editor_property("font"); f.size = 48
        o.set_editor_property("font", f)
        o.set_editor_property("color_and_opacity", unreal.SlateColor(unreal.LinearColor(0.8, 0.05, 0.05, 1)))
wbp.modify()
unreal.BlueprintEditorLibrary.compile_blueprint(wbp)
unreal.EditorAssetLibrary.save_loaded_asset(wbp, only_if_is_dirty=False)
open(unreal.Paths.project_saved_dir() + "style_loading.txt", "w").write("\n".join(out))
