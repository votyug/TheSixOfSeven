# Generates Blueprint node text (Ctrl+V into the graph) for BP_LevelTransition and BP_CutscenePlayer.
import uuid, os
H = os.path.dirname(os.path.abspath(__file__))
GI = "/Script/Engine.BlueprintGeneratedClass'/Game/Volodymyr/Level/GI_TheSix.GI_TheSix_C'"
def C(p): return f"/Script/CoreUObject.Class'{p}'"
GS = C("/Script/Engine.GameplayStatics"); KSL = C("/Script/Engine.KismetSystemLibrary")
KML = C("/Script/Engine.KismetMathLibrary"); KStr = C("/Script/Engine.KismetStringLibrary")
ACTOR = C("/Script/Engine.Actor")

class G:
    def __init__(s): s.nodes = []; s.n = 0
    def node(s, cls, header, x, y, pins):
        s.n += 1
        nd = {"name": f"{cls.split('.')[-1]}_{s.n}", "cls": cls, "header": header, "x": x, "y": y, "pins": {}}
        for p in pins:
            name, d, cat = p[0], p[1], p[2]
            extra = p[3] if len(p) > 3 else ""
            nd["pins"][name] = {"id": uuid.uuid4().hex.upper(), "dir": d, "cat": cat, "extra": extra, "links": []}
        s.nodes.append(nd); return nd
    def link(s, a, ap, b, bp):
        pa, pb = a["pins"][ap], b["pins"][bp]
        pa["links"].append(f"{b['name']} {pb['id']}"); pb["links"].append(f"{a['name']} {pa['id']}")
    def text(s):
        out = []
        for nd in s.nodes:
            out.append(f'Begin Object Class={nd["cls"]} Name="{nd["name"]}"')
            for h in nd["header"]: out.append("   " + h)
            out.append(f"   NodePosX={nd['x']}"); out.append(f"   NodePosY={nd['y']}")
            out.append(f"   NodeGuid={uuid.uuid4().hex.upper()}")
            for pn, p in nd["pins"].items():
                s_ = f'   CustomProperties Pin (PinId={p["id"]},PinName="{pn}",'
                if p["dir"] == "out": s_ += 'Direction="EGPD_Output",'
                s_ += p["cat"] + ","
                if p["extra"]: s_ += p["extra"] + ","
                if p["links"]: s_ += "LinkedTo=(" + ",".join(p["links"]) + ",),"
                out.append(s_ + ")")
            out.append("End Object")
        return "\n".join(out) + "\n"

EX = 'PinType.PinCategory="exec"'
def OBJ(cls): return f'PinType.PinCategory="object",PinType.PinSubCategoryObject="{cls}"'
INT = 'PinType.PinCategory="int"'; BOOL = 'PinType.PinCategory="bool"'
STR = 'PinType.PinCategory="string"'; NAME = 'PinType.PinCategory="name"'
FLT = 'PinType.PinCategory="real",PinType.PinSubCategory="float"'
HID = "bHidden=True"
K = "/Script/BlueprintGraph."

def func(g, parent, name, x, y, pins, pure=False):
    h = [f'FunctionReference=(MemberParent="{parent}",MemberName="{name}")']
    if pure: h.append("bIsPureFunc=True")
    return g.node(K + "K2Node_CallFunction", h, x, y, pins)
def wc(): return ("WorldContextObject", "in", OBJ(C("/Script/CoreUObject.Object")), HID)
def event(g, parent, name, x, y, pins):
    return g.node(K + "K2Node_Event", [f'EventReference=(MemberParent="{parent}",MemberName="{name}")', "bOverrideFunction=True"], x, y, [("then", "out", EX)] + pins)
def get_gi(g, x, y):
    return func(g, GS, "GetGameInstance", x, y, [wc(), ("ReturnValue", "out", OBJ(C("/Script/Engine.GameInstance")))], True)
def cast_gi(g, x, y):
    return g.node(K + "K2Node_DynamicCast", [f'TargetType="{GI}"'], x, y, [
        ("execute", "in", EX), ("then", "out", EX), ("CastFailed", "out", EX),
        ("Object", "in", OBJ(C("/Script/CoreUObject.Object"))), ("AsGI The Six", "out", OBJ(GI)), ("bSuccess", "out", BOOL, HID)])
def gi_get(g, var, cat, x, y):
    return g.node(K + "K2Node_VariableGet", [f'VariableReference=(MemberParent="{GI}",MemberName="{var}")'], x, y,
                  [(var, "out", cat), ("self", "in", OBJ(GI))])
def gi_set(g, var, cat, x, y, default=None):
    return g.node(K + "K2Node_VariableSet", [f'VariableReference=(MemberParent="{GI}",MemberName="{var}")'], x, y,
                  [("execute", "in", EX), ("then", "out", EX), (var, "in", cat, f'DefaultValue="{default}"' if default else ""),
                   ("Output_Get", "out", cat), ("self", "in", OBJ(GI))])

# ---------------- BP_LevelTransition
g = G()
ev = event(g, ACTOR, "ReceiveActorBeginOverlap", 0, 0, [("OtherActor", "out", OBJ(ACTOR))])
pp = func(g, GS, "GetPlayerPawn", 0, 200, [wc(), ("PlayerIndex", "in", INT, 'DefaultValue="0"'), ("ReturnValue", "out", OBJ(C("/Script/Engine.Pawn")))], True)
eq = func(g, KML, "EqualEqual_ObjectObject", 300, 150, [("A", "in", OBJ(C("/Script/CoreUObject.Object"))), ("B", "in", OBJ(C("/Script/CoreUObject.Object"))), ("ReturnValue", "out", BOOL)], True)
br = g.node(K + "K2Node_IfThenElse", [], 550, 0, [("execute", "in", EX), ("Condition", "in", BOOL), ("then", "out", EX), ("else", "out", EX)])
gg = get_gi(g, 550, 250)
cs = cast_gi(g, 800, 0)
lc = gi_get(g, "LevelChanges", INT, 1100, 250)
add = func(g, KML, "Add_IntInt", 1300, 250, [("A", "in", INT), ("B", "in", INT, 'DefaultValue="1"'), ("ReturnValue", "out", INT)], True)
slc = gi_set(g, "LevelChanges", INT, 1500, 0)
cur = func(g, GS, "GetCurrentLevelName", 1500, 250, [("execute", "in", EX), ("then", "out", EX), wc(), ("bRemovePrefixString", "in", BOOL, 'DefaultValue="true"'), ("ReturnValue", "out", STR)])
sll = gi_set(g, "LastLevel", STR, 1800, 0)
pc = func(g, GS, "GetPlayerController", 1800, 250, [wc(), ("PlayerIndex", "in", INT, 'DefaultValue="0"'), ("ReturnValue", "out", OBJ(C("/Script/Engine.PlayerController")))], True)
cw = g.node("/Script/UMGEditor.K2Node_CreateWidget", [], 2100, 0, [("execute", "in", EX), ("then", "out", EX),
    ("Class", "in", f'PinType.PinCategory="class",PinType.PinSubCategoryObject="{C("/Script/UMG.UserWidget")}"', 'DefaultObject="/Game/Volodymyr/Level/WBP_Loading.WBP_Loading_C"'),
    ("OwningPlayer", "in", OBJ(C("/Script/Engine.PlayerController"))), ("ReturnValue", "out", OBJ(C("/Script/UMG.UserWidget")))])
atv = func(g, C("/Script/UMG.UserWidget"), "AddToViewport", 2400, 0, [("execute", "in", EX), ("then", "out", EX), ("self", "in", OBJ(C("/Script/UMG.UserWidget"))), ("ZOrder", "in", INT, 'DefaultValue="0"')])
dl = func(g, KSL, "Delay", 2700, 0, [("execute", "in", EX), ("then", "out", EX), wc(), ("Duration", "in", FLT, 'DefaultValue="1.000000"'),
    ("LatentInfo", "in", f'PinType.PinCategory="struct",PinType.PinSubCategoryObject="/Script/CoreUObject.ScriptStruct\'/Script/Engine.LatentActionInfo\'"', HID)])
tl = g.node(K + "K2Node_VariableGet", ['VariableReference=(MemberName="TargetLevel",bSelfContext=True)'], 2700, 250, [("TargetLevel", "out", NAME)])
op = func(g, GS, "OpenLevel", 3000, 0, [("execute", "in", EX), ("then", "out", EX), wc(), ("LevelName", "in", NAME), ("bAbsolute", "in", BOOL, 'DefaultValue="true"'), ("Options", "in", STR)])
g.link(ev, "then", br, "execute"); g.link(ev, "OtherActor", eq, "A"); g.link(pp, "ReturnValue", eq, "B"); g.link(eq, "ReturnValue", br, "Condition")
g.link(br, "then", cs, "execute"); g.link(gg, "ReturnValue", cs, "Object")
g.link(cs, "then", slc, "execute"); g.link(cs, "AsGI The Six", lc, "self"); g.link(lc, "LevelChanges", add, "A"); g.link(add, "ReturnValue", slc, "LevelChanges"); g.link(cs, "AsGI The Six", slc, "self")
g.link(slc, "then", cur, "execute"); g.link(cur, "then", sll, "execute"); g.link(cur, "ReturnValue", sll, "LastLevel"); g.link(cs, "AsGI The Six", sll, "self")
g.link(sll, "then", cw, "execute"); g.link(pc, "ReturnValue", cw, "OwningPlayer"); g.link(cw, "then", atv, "execute"); g.link(cw, "ReturnValue", atv, "self")
g.link(atv, "then", dl, "execute"); g.link(dl, "then", op, "execute"); g.link(tl, "TargetLevel", op, "LevelName")
# BeginPlay: show the state that came over from the previous level
bp = event(g, ACTOR, "ReceiveBeginPlay", 0, 600, [])
gg2 = get_gi(g, 0, 800)
cs2 = cast_gi(g, 300, 600)
ll2 = gi_get(g, "LastLevel", STR, 600, 850)
lc2 = gi_get(g, "LevelChanges", INT, 600, 1000)
its = func(g, C("/Script/Engine.KismetStringLibrary"), "Conv_IntToString", 850, 1000, [("InInt", "in", INT), ("ReturnValue", "out", STR)], True)
c1 = func(g, KStr, "Concat_StrStr", 850, 800, [("A", "in", STR, 'DefaultValue="Came from: "'), ("B", "in", STR), ("ReturnValue", "out", STR)], True)
c2 = func(g, KStr, "Concat_StrStr", 1100, 800, [("A", "in", STR), ("B", "in", STR, 'DefaultValue=" | level changes: "'), ("ReturnValue", "out", STR)], True)
c3 = func(g, KStr, "Concat_StrStr", 1350, 800, [("A", "in", STR), ("B", "in", STR), ("ReturnValue", "out", STR)], True)
pr = func(g, KSL, "PrintString", 1600, 600, [("execute", "in", EX), ("then", "out", EX), wc(), ("InString", "in", STR),
    ("bPrintToScreen", "in", BOOL, 'DefaultValue="true"'), ("bPrintToLog", "in", BOOL, 'DefaultValue="true"'), ("Duration", "in", FLT, 'DefaultValue="6.000000"')])
g.link(bp, "then", cs2, "execute"); g.link(gg2, "ReturnValue", cs2, "Object"); g.link(cs2, "then", pr, "execute")
g.link(cs2, "AsGI The Six", ll2, "self"); g.link(cs2, "AsGI The Six", lc2, "self")
g.link(ll2, "LastLevel", c1, "B"); g.link(c1, "ReturnValue", c2, "A"); g.link(lc2, "LevelChanges", its, "InInt")
g.link(c2, "ReturnValue", c3, "A"); g.link(its, "ReturnValue", c3, "B"); g.link(c3, "ReturnValue", pr, "InString")
open(os.path.join(H, "paste", "6_BP_LevelTransition.txt"), "w").write(g.text())

# ---------------- BP_CutscenePlayer
g = G()
bp = event(g, ACTOR, "ReceiveBeginPlay", 0, 0, [])
gg = get_gi(g, 0, 200)
cs = cast_gi(g, 250, 0)
ip = gi_get(g, "IntroPlayed", BOOL, 550, 250)
br = g.node(K + "K2Node_IfThenElse", [], 550, 0, [("execute", "in", EX), ("Condition", "in", BOOL), ("then", "out", EX), ("else", "out", EX)])
sip = gi_set(g, "IntroPlayed", BOOL, 800, 0, "true")
pc = func(g, GS, "GetPlayerController", 800, 300, [wc(), ("PlayerIndex", "in", INT, 'DefaultValue="0"'), ("ReturnValue", "out", OBJ(C("/Script/Engine.PlayerController")))], True)
di = func(g, ACTOR, "DisableInput", 1100, 0, [("execute", "in", EX), ("then", "out", EX), ("self", "in", OBJ(ACTOR)), ("PlayerController", "in", OBJ(C("/Script/Engine.PlayerController")))])
LSP = C("/Script/LevelSequence.LevelSequencePlayer")
cr = func(g, LSP, "CreateLevelSequencePlayer", 1400, 0, [("execute", "in", EX), ("then", "out", EX), wc(),
    ("LevelSequence", "in", OBJ(C("/Script/LevelSequence.LevelSequence")), 'DefaultObject="/Game/Volodymyr/Cutscene/LS_Intro.LS_Intro"'),
    ("ReturnValue", "out", OBJ(LSP))])
pl = func(g, C("/Script/MovieScene.MovieSceneSequencePlayer"), "Play", 1800, 0, [("execute", "in", EX), ("then", "out", EX), ("self", "in", OBJ(C("/Script/MovieScene.MovieSceneSequencePlayer")))])
dl = func(g, KSL, "Delay", 2100, 0, [("execute", "in", EX), ("then", "out", EX), wc(), ("Duration", "in", FLT, 'DefaultValue="5.000000"'),
    ("LatentInfo", "in", f'PinType.PinCategory="struct",PinType.PinSubCategoryObject="/Script/CoreUObject.ScriptStruct\'/Script/Engine.LatentActionInfo\'"', HID)])
en = func(g, ACTOR, "EnableInput", 2400, 0, [("execute", "in", EX), ("then", "out", EX), ("self", "in", OBJ(ACTOR)), ("PlayerController", "in", OBJ(C("/Script/Engine.PlayerController")))])
g.link(bp, "then", cs, "execute"); g.link(gg, "ReturnValue", cs, "Object"); g.link(cs, "then", br, "execute")
g.link(cs, "AsGI The Six", ip, "self"); g.link(ip, "IntroPlayed", br, "Condition")
g.link(br, "else", sip, "execute"); g.link(cs, "AsGI The Six", sip, "self")
g.link(sip, "then", di, "execute"); g.link(pc, "ReturnValue", di, "self"); g.link(pc, "ReturnValue", di, "PlayerController")
g.link(di, "then", cr, "execute"); g.link(cr, "then", pl, "execute"); g.link(cr, "ReturnValue", pl, "self")
g.link(pl, "then", dl, "execute"); g.link(dl, "then", en, "execute"); g.link(pc, "ReturnValue", en, "self"); g.link(pc, "ReturnValue", en, "PlayerController")
open(os.path.join(H, "paste", "7_BP_CutscenePlayer.txt"), "w").write(g.text())
print("ok")
