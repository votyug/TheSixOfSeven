# Generates nodes for BP_Enemy: ignore the player while he hides (Cast -> IsHiding -> Branch).
import os, importlib.util
spec = importlib.util.spec_from_file_location("g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_paste_level.py"))
PL = "/Script/Engine.BlueprintGeneratedClass'/Game/Anton/Blueprints/BP_PlayerCharacter.BP_PlayerCharacter_C'"
src = open(spec.origin).read().split("# ---------------- BP_LevelTransition")[0]
ns = {"__file__": spec.origin}; exec(src, ns)
G, K, EX, OBJ, BOOL, HID, C = ns["G"], ns["K"], ns["EX"], ns["OBJ"], ns["BOOL"], ns["HID"], ns["C"]
g = G()
cs = g.node(K + "K2Node_DynamicCast", [f'TargetType="{PL}"'], 0, 0, [("execute", "in", EX), ("then", "out", EX), ("CastFailed", "out", EX),
    ("Object", "in", OBJ(C("/Script/CoreUObject.Object"))), ("AsBP Player Character", "out", OBJ(PL)), ("bSuccess", "out", BOOL, HID)])
gv = g.node(K + "K2Node_VariableGet", [f'VariableReference=(MemberParent="{PL}",MemberName="IsHiding")'], 0, 200, [("IsHiding", "out", BOOL), ("self", "in", OBJ(PL))])
br = g.node(K + "K2Node_IfThenElse", [], 300, 0, [("execute", "in", EX), ("Condition", "in", BOOL), ("then", "out", EX), ("else", "out", EX)])
g.link(cs, "then", br, "execute"); g.link(cs, "AsBP Player Character", gv, "self"); g.link(gv, "IsHiding", br, "Condition")
open(os.path.join(os.path.dirname(spec.origin), "paste", "8_BP_Enemy_Hiding.txt"), "w").write(g.text())
print("ok")
