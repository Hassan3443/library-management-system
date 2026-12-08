# -*- coding: utf-8 -*-
"""Library Management System - DFD level 1, A3 landscape.
Hand-placed geometry (no automatic layout): every box, store and flow route below
is an explicit millimetre coordinate on the 420 x 297 page. Renders dfd1.svg and
verifies crossings, box penetration, label collisions and arrowhead clearance."""
import math, os
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

def _font(cands):
    for p in cands:
        if os.path.exists(p):
            return p
    raise SystemExit("no usable font found; tried: " + ", ".join(cands))

# text metrics are measured with the same font that renders, so keep these exact
FONT  = _font(["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
               "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
FONTB = _font(["/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
               "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"])
_c = {}
def tw(s, size, bold=False):
    k = (size, bold)
    if k not in _c: _c[k] = ImageFont.truetype(FONTB if bold else FONT, 400)
    return _c[k].getlength(s)/400.0*size

PAGE_W, PAGE_H = 420.0, 297.0
ML, MR = 14.0, 406.0
BOX_H, ID_H = 23.0, 6.0
LBL = 2.5; LH = 2.95

B1 = dict(y=18.0,  h=87.0,  cap="BAND 1   CATALOGUE")
B2 = dict(y=108.0, h=96.0, cap="BAND 2   LENDING")
B3 = dict(y=207.0, h=87.0,  cap="BAND 3   ACCOUNTS")

PROC, STORE, STRIP = {}, {}, {}
def proc(pid, x0, y0, w, label, name_lines):
    PROC[pid] = dict(x0=x0, y0=y0, x1=x0+w, y1=y0+BOX_H, label=label, nl=name_lines)
def store(sid, x0, yc, w, h=11.0, sid_lab="", nm=""):
    STORE[sid] = dict(x0=x0, y0=yc-h/2, x1=x0+w, y1=yc+h/2, yc=yc, id=sid_lab, nm=nm)

# ---------- BAND 1 -----------------------------------------------------------
Y = B1["y"]
STRIP["M1"] = (ML, Y+1.6, MR, Y+10.6);  STRIP["L1"] = (ML, Y+76.4, MR, Y+86.0)
proc("1.0", 14.0, Y+32, 36.0, "1.0", ["Search Books"])
proc("2.0", 352.0, Y+32, 36.0, "2.0", ["Maintain", "Catalogue"])
store("D1", 193.0, Y+37, 34.0, 11.0, "D1", "Books")
store("D2", 193.0, Y+51, 34.0, 11.0, "D2", "Book Copies")

# ---------- BAND 2 -----------------------------------------------------------
Y = B2["y"]
STRIP["M2"] = (ML, Y+1.6, MR, Y+10.6);  STRIP["L2"] = (ML, Y+85.4, MR, Y+95.0)
proc("3.0", 14.0, Y+34, 36.0, "3.0", ["Process Borrow", "Requests"])
proc("4.0", 112.0, Y+34, 36.0, "4.0", ["Process Returns"])
proc("5.0", 210.0, Y+34, 36.0, "5.0", ["Manage", "Reservations"])
proc("6.0", 308.0, Y+34, 36.0, "6.0", ["Track Overdue", "and Fines"])
store("D2a",  68.0, Y+37, 26.0, 11.0, "D2", "Book Copies")
store("D4a",  68.0, Y+53, 26.0, 11.0, "D4", "Loans")
store("D6",  160.0, Y+37, 26.0, 11.0, "D6", "Reservations")
store("D2b", 160.0, Y+53, 26.0, 11.0, "D2", "Book Copies")
store("D7",  266.0, Y+37, 26.0, 11.0, "D7", "Notifications")
store("D4b", 266.0, Y+53, 26.0, 11.0, "D4", "Loans")
store("D5",  372.0, Y+37, 26.0, 11.0, "D5", "Fines")
store("D3a", 362.0, Y+53, 26.0, 11.0, "D3", "Users")

# ---------- BAND 3 -----------------------------------------------------------
Y = B3["y"]
STRIP["M3"] = (ML, Y+1.6, MR, Y+10.6);  STRIP["L3"] = (ML, Y+76.4, MR, Y+86.0)
proc("7.0", 14.0, Y+32, 36.0, "7.0", ["Register and", "Authenticate"])
proc("8.0", 352.0, Y+32, 36.0, "8.0", ["Maintain Member", "Accounts"])
store("D3b", 193.0, Y+43, 34.0, 11.0, "D3", "Users")

REPEATED = {"D1":False, "D2":True, "D2a":True, "D2b":True, "D3a":True, "D3b":True,
            "D4a":True, "D4b":True, "D5":False, "D6":False, "D7":False}

# ---------------------------------------------------------------------------
FLOWS = []
def flow(fid, name, src, dst, pts, side=None, band=None, maxw=None, lx=None, ly=None):
    """side: which side of the run the label sits above; lx/ly optional override"""
    FLOWS.append(dict(fid=fid, name=name, src=src, dst=dst, pts=pts,
                      side=side, band=band, maxw=maxw, lx=lx, ly=ly))

def px(pid, side, off=0.0):
    b = PROC[pid]
    if side == "l": return (b["x0"], b["y0"]+BOX_H/2+off)
    if side == "r": return (b["x1"], b["y0"]+BOX_H/2+off)
    if side == "t": return (b["x0"]+off, b["y0"])
    if side == "b": return (b["x0"]+off, b["y1"])
def sx(sid, side, y):
    b = STORE[sid]
    return (b["x0"] if side=="l" else b["x1"], y)

# ---------- BAND 1 flows -----------------------------------------------------
y = B1["y"]; mb = STRIP["M1"][3]; lt = STRIP["L1"][1]
flow("F01","Search criteria","M","1.0",[(20.0,mb),(20.0,y+32)],"ent","M1")
flow("F02","Book details with availability","1.0","M",[(44.0,y+32),(44.0,mb)],"ent","M1")
flow("F03","Book record","D1","1.0",[sx("D1","l",y+37),(50.0,y+37)],"store")
flow("F04","Copy status","D2","1.0",[sx("D2","l",y+51),(50.0,y+51)],"store")
flow("F05","Catalogue change set","L","2.0",[(362.0,lt),(362.0,y+55)],"ent","L1")
flow("F06","Catalogue change outcome","2.0","L",[(382.0,y+55),(382.0,lt)],"ent","L1")
flow("F07","Book record","2.0","D1",[(352.0,y+37),sx("D1","r",y+37)],"store")
flow("F08","Copy record","2.0","D2",[(352.0,y+51),sx("D2","r",y+51)],"store")

# ---------- BAND 2 flows -----------------------------------------------------
y = B2["y"]; mb = STRIP["M2"][3]; lt = STRIP["L2"][1]
flow("F09","Borrow request","M","3.0",[(20.0,mb),(20.0,y+34)],"ent","M2")
flow("F10","Request status","3.0","M",[(44.0,y+34),(44.0,mb)],"ent","M2")
flow("F11","Copy status","D2a","3.0",[sx("D2a","l",y+37),(50.0,y+37)],"store")
flow("F12","Loan record","3.0","D4a",[(50.0,y+53),sx("D4a","l",y+53)],"store")
flow("F13","Pending borrow request","3.0","L",[(42.0,y+57),(42.0,lt)],"ent","L2")
flow("F14","Borrow decision","L","3.0",[(20.0,lt),(20.0,y+57)],"ent","L2")
flow("F15","Approved borrow request","3.0","4.0",
     [(48.0,y+57),(48.0,y+70),(114.0,y+70),(114.0,y+57)],"ip")
flow("F16","Return notice","M","4.0",[(120.0,mb),(120.0,y+34)],"ent","M2")
flow("F17","Loan history","4.0","M",[(144.0,y+34),(144.0,mb)],"ent","M2")
flow("F18","Return confirmation","L","4.0",[(132.0,lt),(132.0,y+57)],"ent","L2")
flow("F19","Loan record","4.0","D4a",[(112.0,y+53),sx("D4a","r",y+53)],"store")
flow("F20","Copy record","4.0","D2a",[(112.0,y+37),sx("D2a","r",y+37)],"store")
flow("F21","Returned copy","4.0","5.0",
     [(148.0,y+57),(148.0,y+70),(214.0,y+70),(214.0,y+57)],"ip")
flow("F22","Reservation instruction","M","5.0",[(216.0,mb),(216.0,y+34)],"ent","M2")
flow("F23","Reservation notice","5.0","M",[(240.0,y+34),(240.0,mb)],"ent","M2")
flow("F24","Queue entry","5.0","D6",[(210.0,y+35),sx("D6","r",y+35)],"store")
flow("F25","Waiting queue","D6","5.0",[sx("D6","r",y+41),(210.0,y+41)],"store")
flow("F47","Copy hold","5.0","D2b",[(210.0,y+53),sx("D2b","r",y+53)],"store")
flow("F26","Availability notice","5.0","D7",[(246.0,y+37),sx("D7","l",y+37)],"store")
flow("F27","Reservation queue request","L","5.0",[(222.0,lt),(222.0,y+57)],"ent","L2")
flow("F28","Reservation queue","5.0","L",[(240.0,y+57),(240.0,lt)],"ent","L2")
flow("F29","Loan record","D4b","6.0",[sx("D4b","r",y+53),(308.0,y+53)],"store")
flow("F30","Fine ledger entry","6.0","D5",[(344.0,y+35),sx("D5","l",y+35)],"store")
flow("F31","Fine ledger entry","D5","6.0",[sx("D5","l",y+41),(344.0,y+41)],"store")
flow("F32","Due notice","6.0","D7",[(308.0,y+37),sx("D7","r",y+37)],"store")
flow("F33","Loan and fine statement","6.0","M",[(320.0,y+34),(320.0,mb)],"ent","M2")
flow("F34","Overdue report","6.0","L",[(316.0,y+57),(316.0,lt)],"ent","L2")
flow("F35","Fine payment","L","6.0",[(340.0,lt),(340.0,y+57)],"ent","L2")
flow("F36","Member contact details","D3a","6.0",[sx("D3a","l",y+53),(344.0,y+53)],"store")

# ---------- BAND 3 flows -----------------------------------------------------
y = B3["y"]; mb = STRIP["M3"][3]; lt = STRIP["L3"][1]
flow("F37","Access credentials","M","7.0",[(20.0,mb),(20.0,y+32)],"ent","M3")
flow("F38","Login result","7.0","M",[(44.0,y+32),(44.0,mb)],"ent","M3")
flow("F39","Access credentials","L","7.0",[(20.0,lt),(20.0,y+55)],"ent","L3")
flow("F40","Login result","7.0","L",[(44.0,y+55),(44.0,lt)],"ent","L3")
flow("F41","Member account record","7.0","D3b",[(50.0,y+40),sx("D3b","l",y+40)],"store")
flow("F42","Stored credentials","D3b","7.0",[sx("D3b","l",y+46),(50.0,y+46)],"store")
flow("F43","Member account update","8.0","D3b",[(352.0,y+40),sx("D3b","r",y+40)],"store")
flow("F44","Member account record","D3b","8.0",[sx("D3b","r",y+46),(352.0,y+46)],"store")
flow("F45","Member account command","L","8.0",[(362.0,lt),(362.0,y+55)],"ent","L3")
flow("F46","Member list","8.0","L",[(382.0,y+55),(382.0,lt)],"ent","L3")

# ---------------------------------------------------------------------------
# label placement (hand-tuned rules, explicit side per flow)
# ---------------------------------------------------------------------------
ENT_SIDE = {  # flow id -> ("L"/"R", max width)
 "F01":("R",18),"F02":("R",20),"F05":("L",20),"F06":("R",20),
 "F09":("R",18),"F10":("R",20),"F13":("R",20),"F14":("R",18),
 "F16":("R",20),"F17":("R",20),"F18":("R",20),
 "F22":("R",20),"F23":("R",20),"F27":("R",14),"F28":("R",20),
 "F33":("R",20),"F34":("R",18),"F35":("R",18),
 "F37":("R",20),"F38":("R",20),"F39":("R",20),"F40":("R",20),
 "F45":("L",20),"F46":("R",20)}

def band_of(strip):
    return {"M1":B1,"L1":B1,"M2":B2,"L2":B2,"M3":B3,"L3":B3}[strip]

def wrap(text, size, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur+" "+w).strip()
        if tw(t, size) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

for f in FLOWS:
    pts = f["pts"]
    if f["side"] == "ent":
        strip = f["band"]; b = band_of(strip)
        x = pts[0][0]
        side, maxw = ENT_SIDE[f["fid"]]
        lines = wrap(f["name"], LBL, maxw)
        wmax = max(tw(t, LBL) for t in lines)
        anchor = "start" if side == "R" else "end"
        lx = x+2.0 if side == "R" else x-2.0
        if strip.startswith("M"):
            last = b["y"]+10.6 + 2.0 + LBL*0.72 + (len(lines)-1)*LH   # below member strip
        else:
            last = b["y"]+b["h"]-10.6 - 3.4                          # above librarian strip
        f.update(lines=lines, lx=lx, ly=last, anchor=anchor, lsize=wmax)
        x0 = lx if anchor=="start" else lx-wmax
        f["lbox"] = (x0, last-(len(lines)-1)*LH-LBL*0.72, x0+wmax, last+LBL*0.22)
    elif f["side"] == "store":
        a, bb = pts[0], pts[-1]
        x0r, x1r = min(a[0],bb[0]), max(a[0],bb[0])
        dst_left = bb[0] <= a[0]
        maxw = (x1r - x0r) - 4.0
        lines = wrap(f["name"], LBL, maxw)
        wmax = max(tw(t, LBL) for t in lines)
        anchor = "start" if dst_left else "end"
        lx = bb[0]+3.0 if dst_left else bb[0]-3.0
        last = a[1] - 2.0
        f.update(lines=lines, lx=lx, ly=last, anchor=anchor, lsize=wmax)
        x0 = lx if anchor=="start" else lx-wmax
        f["lbox"] = (x0, last-(len(lines)-1)*LH-LBL*0.72, x0+wmax, last+LBL*0.22)
    else:  # ip: above the middle horizontal segment
        h = pts[1]
        lines = wrap(f["name"], LBL, 60)
        wmax = max(tw(t, LBL) for t in lines)
        lx = (h[0]+pts[2][0])/2.0
        last = h[1] - 2.0
        f.update(lines=lines, lx=lx, ly=last, anchor="middle", lsize=wmax)
        f["lbox"] = (lx-wmax/2, last-(len(lines)-1)*LH-LBL*0.72, lx+wmax/2, last+LBL*0.22)

def segs(pts): return [(pts[i],pts[i+1]) for i in range(len(pts)-1)]

def seg_pt_dist(a,b,p):
    ax,ay=a; bx,by=b; px,py=p; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    if L2==0: return math.hypot(px-ax,py-ay)
    t=max(0.0,min(1.0,((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def orient(a,b,c):
    v=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    return 0 if abs(v)<1e-9 else (1 if v>0 else -1)
def on_seg(a,b,c):
    return min(a[0],b[0])-1e-9<=c[0]<=max(a[0],b[0])+1e-9 and min(a[1],b[1])-1e-9<=c[1]<=max(a[1],b[1])+1e-9
def seg_seg_dist(a,b,c,d):
    o1,o2,o3,o4=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if o1!=o2 and o3!=o4 and o1 and o2 and o3 and o4: return 0.0
    return min(seg_pt_dist(a,b,c),seg_pt_dist(a,b,d),seg_pt_dist(c,d,a),seg_pt_dist(c,d,b))
def rect_seg_dist(r,a,b):
    x0,y0,x1,y1=r
    for p in (a,b):
        if x0-1e-9<=p[0]<=x1+1e-9 and y0-1e-9<=p[1]<=y1+1e-9: return 0.0
    d=1e9
    for e in [((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]:
        d=min(d,seg_seg_dist(a,b,e[0],e[1]))
    return d
def segs_cross(s1,s2):
    a,b=s1; c,d=s2
    for p in (a,b):
        for q in (c,d):
            if math.hypot(p[0]-q[0],p[1]-q[1])<1e-6: return False
    o1,o2,o3,o4=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if o1!=o2 and o3!=o4 and o1 and o2 and o3 and o4: return True
    for p,seg in ((c,(a,b)),(d,(a,b)),(a,(c,d)),(b,(c,d))):
        if orient(seg[0],seg[1],p)==0 and on_seg(seg[0],seg[1],p): return True
    return False
def ov(r1,r2,pad=0.0):
    return not (r1[2]+pad<=r2[0] or r2[2]+pad<=r1[0] or r1[3]+pad<=r2[1] or r2[3]+pad<=r1[1])

ALLBOX={}
for k in PROC: ALLBOX[("P",k)]=(PROC[k]["x0"],PROC[k]["y0"],PROC[k]["x1"],PROC[k]["y1"])
for k in STORE: ALLBOX[("S",k)]=(STORE[k]["x0"],STORE[k]["y0"],STORE[k]["x1"],STORE[k]["y1"])
for k,v in STRIP.items(): ALLBOX[("E",k)]=v

def check(verbose=True):
    prob=[]
    for i in range(len(FLOWS)):
        for j in range(i+1,len(FLOWS)):
            for s1 in segs(FLOWS[i]["pts"]):
                for s2 in segs(FLOWS[j]["pts"]):
                    if segs_cross(s1,s2):
                        prob.append("CROSS %s x %s %s %s"%(FLOWS[i]["fid"],FLOWS[j]["fid"],s1,s2))
    for f in FLOWS:
        for s in segs(f["pts"]):
            for key,r in ALLBOX.items():
                if rect_seg_dist(r,s[0],s[1])<=0.0:
                    ok=False
                    for k in (f["src"],f["dst"]):
                        if k in PROC and key==("P",k): ok=True
                        if k in STORE and key==("S",k): ok=True
                        if k=="M" and key[0]=="E" and key[1].startswith("M"): ok=True
                        if k=="L" and key[0]=="E" and key[1].startswith("L"): ok=True
                    if not ok: prob.append("BOXHIT %s %s %s"%(f["fid"],s,key))
    for f in FLOWS:
        for g in FLOWS:
            for s in segs(g["pts"]):
                if rect_seg_dist(f["lbox"],s[0],s[1])<0.9:
                    prob.append("LBL-LINE %s(%s) vs %s %s"%(f["fid"],f["name"],g["fid"],s))
    for f in FLOWS:
        for key,r in ALLBOX.items():
            if ov(f["lbox"],r,0.5): prob.append("LBL-BOX %s(%s) vs %s"%(f["fid"],f["name"],key))
    for i in range(len(FLOWS)):
        for j in range(i+1,len(FLOWS)):
            if ov(FLOWS[i]["lbox"],FLOWS[j]["lbox"],0.7):
                prob.append("LBL-LBL %s vs %s"%(FLOWS[i]["fid"],FLOWS[j]["fid"]))
    for f in FLOWS:
        a,b=f["pts"][-2],f["pts"][-1]
        L=math.hypot(b[0]-a[0],b[1]-a[1]); f["run"]=L
        if L<12.0: prob.append("CLEAR %s->%s run %.1f"%(f["fid"],f["dst"],L))
    if verbose:
        print("flows:",len(FLOWS),"problems:",len(prob))
        for p in prob: print("  ",p)
    return prob

if __name__ == "__main__":
    check()

# ---------------------------------------------------------------------------
# SVG rendering. Style follows the reference L1 DFD: white page with a faint
# grid, tan-banded processes, open-ended Gane & Sarson stores, salmon entities.
# ---------------------------------------------------------------------------
INK    = "#1f2937"
LINE   = "#1f2937"
GREY   = "#6b7280"
PROC_S = "#8b9096"
BAND_H = "#fbe3c4"
BAND_L = "#dcbe99"
STOR_C = "#dbe6f3"
STOR_S = "#1f2937"
ENT_F  = "#f7d6d2"
ENT_S  = "#6b5b5b"
PANEL  = "#e4e7ea"
GRIDa  = "#f1f2f4"
GRIDb  = "#e6eaed"
ACC    = "#c2410c"

out = []
def add(s): out.append(s)
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def text(x, y, s, size=2.5, anchor="start", bold=False, fill=INK, ls=0.0):
    add('<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="%s" fill="%s"%s%s>%s</text>' % (
        x, y, size, anchor, fill,
        ' font-weight="700"' if bold else '',
        ' letter-spacing="%.2f"' % ls if ls else '', esc(s)))

add('<?xml version="1.0" encoding="UTF-8"?>')
add('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">')
add('<defs><style>text{font-family:"Liberation Sans","Helvetica Neue",Arial,Helvetica,sans-serif;}</style></defs>')
add('<rect x="0" y="0" width="420" height="297" fill="#ffffff"/>')

# ---- faint grid: 10 mm minor, 50 mm major --------------------------------
g = []
x = 0.0
while x <= 420.001:
    mj = abs(x/50.0 - round(x/50.0)) < 1e-6
    g.append('<line x1="%.2f" y1="0" x2="%.2f" y2="297" stroke="%s" stroke-width="%.2f"/>'
             % (x, x, GRIDb if mj else GRIDa, 0.26 if mj else 0.16))
    x += 10.0
y = 0.0
while y <= 297.001:
    mj = abs(y/50.0 - round(y/50.0)) < 1e-6
    g.append('<line x1="0" y1="%.2f" x2="420" y2="%.2f" stroke="%s" stroke-width="%.2f"/>'
             % (y, y, GRIDb if mj else GRIDa, 0.26 if mj else 0.16))
    y += 10.0
add("".join(g))

# ---- title ---------------------------------------------------------------
text(14.0, 10.6, "Library Management System", 5.6, "start", True, "#111827")
text(14.0, 15.4, "Level 1 data flow diagram  \u00b7  Gane & Sarson notation  \u00b7  8 processes, 7 data stores, 47 flows, no line crossings",
     2.65, "start", False, GREY)

# ---- legend --------------------------------------------------------------
ly0 = 9.6
def legend_item(x, kind, label):
    if kind == "proc":
        add('<rect x="%.2f" y="%.2f" width="8" height="5.2" rx="0.9" fill="#ffffff" stroke="none"/>' % (x, ly0-4.0))
        add('<rect x="%.2f" y="%.2f" width="8" height="1.7" fill="%s"/>' % (x, ly0-4.0, BAND_H))
        add('<rect x="%.2f" y="%.2f" width="8" height="5.2" rx="0.9" fill="none" stroke="%s" stroke-width="0.32"/>' % (x, ly0-4.0, PROC_S))
    elif kind == "store":
        add('<path d="M %.2f %.2f H %.2f M %.2f %.2f H %.2f M %.2f %.2f V %.2f" stroke="%s" stroke-width="0.32" fill="none"/>' % (
            x, ly0-4.0, x+9.4, x, ly0+1.2, x+9.4, x, ly0-4.0, ly0+1.2, STOR_S))
        add('<rect x="%.2f" y="%.2f" width="3.1" height="5.2" fill="%s"/>' % (x, ly0-4.0, STOR_C))
        add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.32"/>' % (x+3.1, ly0-4.0, x+3.1, ly0+1.2, STOR_S))
    elif kind == "ent":
        add('<rect x="%.2f" y="%.2f" width="8" height="5.2" fill="%s" stroke="%s" stroke-width="0.35"/>' % (x, ly0-4.0, ENT_F, ENT_S))
    elif kind == "rep":
        add('<rect x="%.2f" y="%.2f" width="8" height="5.2" fill="%s" stroke="%s" stroke-width="0.35"/>' % (x, ly0-4.0, ENT_F, ENT_S))
        add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.85" stroke-linecap="round"/>' % (
            x+0.85, ly0-2.1, x+2.4, ly0-3.65, ACC))
    elif kind == "flow":
        add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.3"/>' % (x, ly0-1.4, x+9, ly0-1.4, LINE))
        add('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s"/>' % (
            x+9, ly0-1.4, x+6.4, ly0-2.05, x+6.4, ly0-0.75, LINE))
    text(x+11.0 if kind != "flow" else x+11.0, ly0-0.6, label, 2.4, "start", False, GREY)

lx0 = 258.0
legend_item(lx0,       "proc",  "process")
legend_item(lx0+36.0,  "store", "data store")
legend_item(lx0+70.0,  "ent",   "entity")
legend_item(lx0+96.0,  "rep",   "repeat")
legend_item(lx0+128.0, "flow",  "flow")

# ---- band frames + captions ---------------------------------------------
for b in (B1, B2, B3):
    y, h = b["y"], b["h"]
    add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="2.2" fill="none" stroke="%s" stroke-width="0.35"/>' % (
        ML-0.5, y, MR-ML+1.0, h, PANEL))
    add('<text x="8.4" y="%.2f" font-size="3.0" font-weight="700" fill="#9aa1a8" text-anchor="middle" letter-spacing="0.45" transform="rotate(-90 8.4 %.2f)">%s</text>' % (
        y+h/2.0, y+h/2.0, esc(b["cap"])))

# ---- external entities: compact boxes, one per process they serve --------
groups = {}
for f in FLOWS:
    if f["side"] != "ent": continue
    pid = f["src"] if f["src"] in PROC else f["dst"]
    groups.setdefault((f["band"], pid), []).append(f["pts"][0][0])
ENTD = []
for (band, pid), xs in groups.items():
    nm = "Library Member" if band.startswith("M") else "Librarian"
    need = tw(nm, 3.05, True) + 7.0
    x0, x1 = min(xs) - 6.0, max(xs) + 6.0
    if x1 - x0 < need:
        c = (x0 + x1) / 2.0
        x0, x1 = c - need / 2.0, c + need / 2.0
    x0 = max(x0, ML - 0.5); x1 = min(x1, MR + 0.5)
    ENTD.append(dict(nm=nm, x0=x0, x1=x1, y0=STRIP[band][1], y1=STRIP[band][3]))
seen = set()
for e in ENTD:
    x0, y0, x1, y1 = e["x0"], e["y0"], e["x1"], e["y1"]
    rep = e["nm"] in seen
    seen.add(e["nm"])
    add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="0.45"/>' % (
        x0, y0, x1-x0, y1-y0, ENT_F, ENT_S))
    text((x0+x1)/2.0, (y0+y1)/2.0 + 1.1, e["nm"], 3.05, "middle", True, "#4a3a3a")
    if rep:
        add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.85" stroke-linecap="round"/>' % (
            x0+0.9, y0+2.5, x0+2.5, y0+0.9, ACC))

# ---- data stores: Gane & Sarson open-ended form --------------------------
right_used = set()
for f in FLOWS:
    for sid in (f["src"], f["dst"]):
        if sid in STORE:
            b = STORE[sid]
            if any(abs(q[0]-b["x1"]) < 0.01 for q in (f["pts"][0], f["pts"][-1])):
                right_used.add(sid)
for sid, s in STORE.items():
    x0, y0, x1, y1 = s["x0"], s["y0"], s["x1"], s["y1"]
    h = y1 - y0
    idw = min(9.6, (x1 - x0) * 0.34)
    add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#ffffff"/>' % (x0, y0, x1-x0, h))
    add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (x0, y0, idw, h, STOR_C))
    xm = x1 + (2.6 if sid in right_used else 0.0)   # mouth runs past an arrow so the head sits inside it
    add('<path d="M %.2f %.2f H %.2f M %.2f %.2f H %.2f M %.2f %.2f V %.2f" stroke="%s" stroke-width="0.45" fill="none"/>' % (
        x0, y0, xm, x0, y1, xm, x0, y0, y1, STOR_S))
    add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.45"/>' % (x0+idw, y0, x0+idw, y1, STOR_S))
    cy = (y0+y1)/2.0
    text(x0+idw/2.0, cy+0.95, s["id"], 2.65, "middle", True, "#111827")
    text(x0+idw+(x1-x0-idw)/2.0, cy+0.92, s["nm"], 2.55, "middle", False, "#111827")
    if REPEATED.get(sid):
        add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.85" stroke-linecap="round"/>' % (
            x0+0.9, y0+2.5, x0+2.5, y0+0.9, ACC))

# ---- processes: white rounded box, tan header band, number at the left ---
for pid, p in PROC.items():
    x0, y0, x1, y1 = p["x0"], p["y0"], p["x1"], p["y1"]
    w, h = x1-x0, y1-y0
    add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="2.0" fill="#ffffff" stroke="%s" stroke-width="0.42"/>' % (
        x0, y0, w, h, PROC_S))
    band = "M %.2f %.2f A 2 2 0 0 1 %.2f %.2f H %.2f A 2 2 0 0 1 %.2f %.2f V %.2f H %.2f Z" % (
        x0, y0+2.0, x0+2.0, y0, x1-2.0, x1, y0+2.0, y0+ID_H, x0)
    add('<path d="%s" fill="%s"/>' % (band, BAND_H))
    add('<path d="%s" fill="none" stroke="%s" stroke-width="0.4"/>' % (band, BAND_L))
    text(x0+2.3, y0+ID_H-1.95, p["label"], 2.9, "start", True, "#5a3a14")
    nl = p["nl"]; n = len(nl)
    base = y0+ID_H + (h-ID_H)/2.0 - (n-1)*3.4/2.0 + 1.15
    for i, ln in enumerate(nl):
        text((x0+x1)/2.0, base+i*3.4, ln, 3.2, "middle", True, "#111827")

# ---- flows: thin black arrows, small grey label above the line -----------
def arrowhead(p, q):
    ang = math.atan2(q[1]-p[1], q[0]-p[0])
    L, W = 2.75, 1.05
    bx, by = q[0]-L*math.cos(ang), q[1]-L*math.sin(ang)
    px, py = -math.sin(ang), math.cos(ang)
    return "%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (q[0],q[1], bx+W*px, by+W*py, bx-W*px, by-W*py)

for f in FLOWS:
    pts = f["pts"]
    d = "M " + " L ".join("%.2f %.2f" % (p[0], p[1]) for p in pts)
    add('<path d="%s" fill="none" stroke="%s" stroke-width="0.3" stroke-linejoin="miter" stroke-linecap="butt"/>' % (d, LINE))
    add('<polygon points="%s" fill="%s"/>' % (arrowhead(pts[-2], pts[-1]), LINE))
    for i, ln in enumerate(f["lines"]):
        yy = f["ly"] - (len(f["lines"])-1-i)*LH
        text(f["lx"], yy, ln, LBL, f["anchor"], False, GREY)

add('</svg>')
svg = "\n".join(out)
open(os.path.join(HERE, "dfd1.svg"), "w").write(svg)
print("wrote dfd1.svg", len(svg), "bytes")
