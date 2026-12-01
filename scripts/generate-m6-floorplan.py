#!/usr/bin/env python3
"""Reproduce the M6 placement only. Default writes build/; never overwrite routed copper.
Run with /usr/bin/python3 (distribution pcbnew). The live KiCad XML is the
connectivity source; verify-m6.py independently compares the M5 electrical freeze.
Coordinates are mm from board top-left, positive Y downward (KiCad).
"""
import argparse, json, os, uuid, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT/'hardware/kicad'
CFG=json.loads((ROOT/'mechanical/m6-envelope.json').read_text())
assert (CFG['board']['width'],CFG['board']['height'],CFG['board']['origin'])==(40,160,[100,100]), 'M6 placement is specific to this outline; revise placement before changing board geometry'
# Deliberate per-block placement: decouplers and feedback are grouped with their IC.
POSITIONS={}
def place(positions):
    for ref,x,y,*angle in positions:
        assert ref not in POSITIONS, ref
        POSITIONS[ref]=(x,y,angle[0] if angle else 0)
place([
 ('RV1',36.4,28,-90),('RV3',36.2,54,-90),('J4',13,5),('CT1',9,22),('C11',5,31,0),('R12',9,31,0),
 ('U4',20,48,90),('C16',16,42,0),('C17',20,42,0),('C18',16,54,0),('C19',20,54,0),
 ('C14',24,42,0),('C15',24,54,0),('R17',23,58,90),('R18',20.5,58,90),('R15',7,36,90),('R16',4.5,36,90),
 ('R13',3,52,0),('R14',17,66.4,90),('C12',6.5,59,180),('C13',4,55,90),('TP7',3,58.5,0),
 ('TP5',23.5,62,0),('TP6',26,58.5,0),('TP8',12,42,0),('TP9',8,42,0),('TP10',12,54,0),('TP11',11,57.5,0),('TP12',14.5,58.5,0),
 ('J9',29,7),('D4',25.5,9,0),('Q3',26,15),('R57',33,15,0),('R58',24,11,0),('R59',27,20,0),
 ('J10',7,48),('Q4',23,25),('Q5',18.5,25),('C52',35,11.5,0),('C55',18.5,30,90),
 ('R60',22,20,0),('R61',27,27,0),('R62',23,30,0),('R63',35,17.5,0),('R64',19,16,0),('R65',19,20,90),
 ('C53',24,35,90),('C54',28,35,90),('RV4',16,35),('TP17',24,39,0),('TP18',28.5,24,0),
 ('CT2',9,67),('RV2',8,77.5,0),('TP14',27,66,0),('R33',12,86,0),('R34',24,67,90),
 ('R19',17,62.75,90),('C20',20,61,0),('C21',16.75,70,90),('L1',20,70),('Q2',25,71),('D3',20,78),
 ('C22',28.5,70,90),('C23',25,76,0),('C24',28.5,74,90),('C25',20,74,0),('C26',25,80,0),('C27',20,84,0),
 ('C34',20,67,0),('R20',29,78,90),('R21',25,84,0),('R22',29,82,90),('R23',15,79,90),('R24',20,64,90),
 ('R25',16,84,0),('R26',24,88,0),('R27',24,92,0),
 ('U6',34,80),('C28',38,81,90),('C29',38,85,90),('R28',34,76,0),('TP13',34,73,0),
 ('U5',32,90,90),('C30',32,84,0),('C31',38,89,90),('R31',28,96,90),('R32',32,96,0),
 ('C32',28.5,100,90),('C33',32,100,0),('R29',38,93,90),('R30',37.5,96,180),
 ('U7',10,100),('U8',22,106),('C35',15,100,90),('C36',27,106,90),('C37',5,100,90),
 ('R35',8,95,0),('R36',12,95,0),('R37',10,106,0),('R38',20,101,0),('R39',24,101,0),('R40',22,112,0),
 ('U9',13,118),('C49',19,121.5,180),('R43',8,113,0),('R44',12,113,0),('R45',8,123,0),('R46',12,123,0),
 ('R47',23.5,115,90),('R48',26,115,90),('R49',20,124,0),('R50',24,123,90),
 ('C40',4,118,90),('C41',8,118,90),('C42',20,119,0),('C43',24,119,0),
 ('U11',33,112),('C48',37,112.5,180),('R41',29.5,107,90),('R42',33,106.5,0),('C38',29.5,111,90),('C39',32.5,109,180),
 ('TP15',31.5,116,0),('C51',37,110,180),
 ('U10',16,136),('C50',21,136,90),('R51',8,127,0),('R52',12,128,0),('R53',11,135,90),('C44',12,132,0),
 ('C45',24,129,0),('TP16',4,125,0),('R54',12,141,0),('R55',16.5,141,90),('C46',22,141,0),('R56',11,145,0),
 ('C47',4,133,90),('J7',1.7,155.5,90),
 ('J1',36.2,146.5,90),('U1',26,146,0),('C1',21,151,90),('C2',29.5,150,180),('C3',27,142,0),
 ('R1',21,156,90),('R2',30,141,90),('R3',24,150,180),('R4',23.5,153,90),('R5',27,152.5,0),
 ('D1',19,142.5,90),('D2',17,146.5,90),('R6',18,149.5,180),('R7',18,152,180),
 ('U2',29,136),('Q1',36,129),('C4',34,132.5,180),('R8',29,129,90),('R9',27,132,0),
 ('J2',35,136,0),('RT1',20,115.5,0),('TP1',20,146,0),('TP2',32,129,0),
 ('U3',30,125,0),('C5',26,123,0),('C6',26,127,0),('C7',34,123,0),('C8',34,127,0),
 ('R10',29.5,126,0),('R11',27,123,0),('C9',26.5,126,90),('C10',27,139,180),('TP3',30.5,132.5,0),('TP4',30.5,153.8,0),
 ('SW1',38,119,90),('J3',10,89,90),
])
# Alignment screw is (+0.955,+1.15) from pad1 in the standard 3296W drawing.


def mm(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def uid(name): return p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'ardf80-ng/m6/'+name)))
def line(board,a,b,layer,width=.1):
    s=p.PCB_SHAPE(); s.SetShape(p.SHAPE_T_SEGMENT); s.SetStart(mm(*a));s.SetEnd(mm(*b));s.SetLayer(layer);s.SetWidth(p.FromMM(width)); s.SetUuid(uid(str((a,b,layer))));board.Add(s)
def rect(board,r,layer):
    x1,y1,x2,y2=r
    for a,b in [((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))]:line(board,a,b,layer)
def text(board,s,x,y,layer=p.Dwgs_User,size=1):
    t=p.PCB_TEXT(board);t.SetText(s);t.SetPosition(mm(x,y));t.SetLayer(layer);t.SetTextSize(mm(size,size));t.SetTextThickness(p.FromMM(.15));t.SetMirrored(layer==p.B_Fab);t.SetUuid(uid(s));board.Add(t)
def keepout(board,name,box,layers,footprints=True,copper=True):
    z=p.ZONE(board);z.SetIsRuleArea(True);z.SetZoneName(name);ls=p.LSET()
    for layer in layers: ls.AddLayer(layer)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks(copper);z.SetDoNotAllowVias(copper);z.SetDoNotAllowZoneFills(copper)
    z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(footprints)
    x1,y1,x2,y2=box; z.Outline().NewOutline()
    for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]:z.Outline().Append(p.FromMM(x),p.FromMM(y))
    z.SetUuid(uid(name));board.Add(z)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,default=ROOT/'build/m6/ardf80-floorplan.kicad_pcb');a=ap.parse_args()
    out=a.output.resolve(); assert not out.is_relative_to(ROOT/'reference')
    if out.exists(): assert not list(p.LoadBoard(str(out)).GetTracks()), 'Refusing to overwrite routed copper'
    out.parent.mkdir(parents=True,exist_ok=True)
    assert not list(p.LoadBoard(str(PROJECT/'ardf80-ng.kicad_pcb')).GetTracks()), 'M6 source must be unrouted'
    project_bytes=(PROJECT/'ardf80-ng.kicad_pro').read_bytes()
    board=p.BOARD()
    board.SetCopperLayerCount(2)
    title=board.GetTitleBlock();title.SetTitle('ARDF80-NG / M6 electromechanical floorplan');title.SetRevision('M6 corrected grip');title.SetComment(0,'Placement only: no tracks, vias, copper pours or fabrication release')
    source=ROOT/'build/m6/source-netlist.xml';source.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['kicad-cli','sch','export','netlist',str(PROJECT/'ardf80-ng.kicad_sch'),'--format','kicadxml','--output',str(source)],check=True)
    netlist=ET.parse(source);nets={};pinmap={}
    for n in netlist.findall('./nets/net'):
        name=n.attrib['name'].replace(' / ', ' {slash} ');net=p.NETINFO_ITEM(board,name);board.Add(net);nets[name]=net
        for node in n.findall('node'):pinmap[node.attrib['ref'],node.attrib['pin']]=name
    rootuuid='e4d3ae82-711c-536c-a9da-1becc2ee04ac' # set from authoritative native root below
    import re
    rootuuid=re.search(r'\(uuid "([^"]+)"\)',(PROJECT/'ardf80-ng.kicad_sch').read_text()).group(1)
    excluded=[]
    for c in netlist.findall('./components/comp'):
        ref=c.attrib['ref']
        if c.find("property[@name='exclude_from_board']") is not None:excluded.append(ref);continue
        assert ref in POSITIONS, 'Missing placement '+ref
        fpid=c.findtext('footprint');lib,name=fpid.split(':',1)
        libpath=PROJECT/'ardf80-ng.pretty' if lib=='ARDF80' else Path(os.getenv('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))/(lib+'.pretty')
        fp=p.FootprintLoad(str(libpath),name);assert fp,ref
        board.Add(fp);fp.SetFPID(p.LIB_ID(lib,name));fp.SetReference(ref);fp.SetValue(c.findtext('value'));fp.SetUuid(uid(ref))
        path='/'+rootuuid+c.find('sheetpath').attrib['tstamps']+c.findtext('tstamps').split()[0]
        fp.SetPath(p.KIID_PATH(path));fp.SetSheetname(c.find('sheetpath').attrib['names']);fp.SetSheetfile(c.find("property[@name='Sheetfile']").attrib['value'])
        for f in c.findall('./fields/field'):
            if f.attrib['name'] not in ('Footprint',):
                fp.SetField(f.attrib['name'],f.text or '')
        if c.find("property[@name='dnp']") is not None:fp.SetAttributes(fp.GetAttributes() | p.FP_DNP)
        fp.SetExcludedFromBOM(c.find("property[@name='exclude_from_bom']") is not None)
        model_override={'U1':'UMW_TP4056_ESOP8','SW1':'SW_CK_JS102011SAQN','J7':'Jack_SameSky_SJ1_3533NG'}.get(ref)
        if model_override:
            fp.Models().clear();model=p.FP_3DMODEL();model.m_Filename='${KIPRJMOD}/ardf80-ng.3dshapes/'+model_override+'.step';fp.Models().push_back(model)
        x,y,angle=POSITIONS[ref];fp.SetPosition(mm(100+x,100+y));fp.SetOrientationDegrees(angle)
        if ref in ('U3','C5','C6','C7','C8'):fp.Flip(fp.GetPosition(),False)
        for pad in fp.Pads():
            name=pinmap.get((ref,pad.GetNumber()))
            if name:pad.SetNet(nets[name])
        for property_field in fp.GetFields(): property_field.SetVisible(False)
        fp.Reference().SetVisible(False) # reference on fabrication layer
        fp.Value().SetVisible(False)
        label=fp.Reference(); label.SetVisible(True); label.SetText(ref);label.SetLayer(p.B_Fab if ref in ('U3','C5','C6','C7','C8') else p.F_Fab)
        label.SetTextSize(mm(.8,.8));label.SetTextThickness(p.FromMM(.1));label.SetPosition(fp.GetPosition())
        fp.SetLocked(ref in ('RV1','RV3','J1','J2','J4','J7','J9','J10','SW1','RT1','CT1','CT2','RV2','RV4'))
    assert set(POSITIONS)=={f.GetReference() for f in board.GetFootprints()}
    for i,(x,y) in enumerate(CFG['board']['holes'],1):
        fp=p.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_3.2mm_M3')
        fp.SetReference('H'+str(i));fp.SetValue('M3 NPTH / PETG boss');fp.SetFPID(p.LIB_ID('MountingHole','MountingHole_3.2mm_M3'))
        fp.SetUuid(uid('H'+str(i)));fp.SetPosition(mm(100+x,100+y));fp.SetAttributes(fp.GetAttributes()|p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES);fp.SetLocked(True)
        fp.Reference().SetVisible(False);fp.Value().SetVisible(False);board.Add(fp)
    # 3mm clipped corners: closed, simple manufacturing outline (40 x160mm bounds).
    pts=[(103,100),(137,100),(140,103),(140,257),(137,260),(103,260),(100,257),(100,103)]
    for start,end in zip(pts,pts[1:]+pts[:1]):line(board,start,end,p.Edge_Cuts,.05)
    for z in CFG['zones']:
        x1,y1,x2,y2=z['rect'];rect(board,[100+x1,100+y1,100+x2,100+y2],p.Dwgs_User)
        text(board,z['id']+' '+z['name'],100+(x1+x2)/2,100+y1+1.5,size=.8)
    # Copper keepouts only where mechanics/ESD dictate. Functional zones are drawings,
    # never plane splits. The thermal land holds the existing RT1 pad, not new copper.
    for i,(x,y) in enumerate(CFG['board']['holes'],1):
        keepout(board,'H%d boss clearance'%i,[100+x-3.3,100+y-3.3,100+x+3.3,100+y+3.3],[p.F_Cu,p.B_Cu],False,True)
    # Cell is longitudinal ABOVE low-profile F.Cu parts, not stacked behind
    # the21mm-tall pots. Height clearance is audited by export/calculate scripts.
    rect(board,[110.6,182.75,129.4,248.25],p.F_Fab)
    text(board,'CELL ABOVE SMD / RT1 F.Cu; retain insulating cradle',120,218,p.F_Fab,.65)
    text(board,'M6 CORRECTION /40x160 /NO ROUTING OR POURS',120,265,size=.9)
    text(board,'TP4: removable enclosure-foil ground',135,255,size=.65)
    board.GetDesignSettings().SetAuxOrigin(mm(100,100));board.GetDesignSettings().SetGridOrigin(mm(100,100))
    p.SaveBoard(str(out),board)
    # KiCad's new-board SWIG object writes default project settings on save.
    # Preserve the authoritative ERC/rule profile for the native project.
    (PROJECT/'ardf80-ng.kicad_pro').write_bytes(project_bytes)
    print(json.dumps({'output':str(out),'footprints':len(list(board.GetFootprints())),'excluded':excluded,'tracks':len(list(board.GetTracks())),'copper_zones':sum(not z.GetIsRuleArea() for z in board.Zones())},indent=2))
if __name__=='__main__':main()
