# Straightens the end of the intro camera flight (look along the corridor).
import unreal
seq = unreal.load_asset("/Game/Volodymyr/Cutscene/LS_Intro")
for b in seq.get_bindings():
    for t in b.get_tracks():
        for s in t.get_sections():
            ch = s.get_all_channels()
            for k in ch[5].get_keys():
                k.set_value(0.0)
            for k in ch[0].get_keys():
                if k.get_value() > 650: k.set_value(550.0)
unreal.EditorAssetLibrary.save_loaded_asset(seq, only_if_is_dirty=False)
unreal.log("fix_intro_camera: done")
