"""Bounded obstacle-aware assistance for ordinary M7B nets only.

M7A copper is read-only. Manual functional corridors, layer preference and
widths constrain each individual net; this is not a whole-board rerouter.
Native KiCad DRC remains the authority, independently of the raster model.
"""
import collections
import heapq
import json
import math
from pathlib import Path
import pcbnew as p
from PIL import Image, ImageDraw

STEP=.05
W,H=801,3201
F,B=p.F_Cu,p.B_Cu
CLEAR=.21

def xy(q):return (p.ToMM(q.GetPosition().x)-100,p.ToMM(q.GetPosition().y)-100)
def pixel(a):return (round(a[0]/STEP),round(a[1]/STEP))
def pos(a):return p.VECTOR2I(p.FromMM(100+a[0]),p.FromMM(100+a[1]))
def ident(q):return q.m_Uuid.AsString()
def connected_sets(board,pads):
    c=board.GetConnectivity();c.Build(board);pending={ident(q):q for q in pads};groups=[]
    while pending:
        _,q=next(iter(pending.items()));ids={ident(q)}|{ident(t) for t in c.GetConnectedItems(q)}
        group=[r for uid,r in pending.items() if uid in ids]
        for r in group:pending.pop(ident(r))
        groups.append(group)
    return groups

def poly(draw,ps):
    for i in range(ps.OutlineCount()):
        outline=ps.COutline(i)
        pts=[pixel((p.ToMM(outline.CPoint(k).x)-100,p.ToMM(outline.CPoint(k).y)-100)) for k in range(outline.PointCount())]
        if pts:draw.polygon(pts,fill=255)

def masks(board,net,width):
    imgs=[Image.new('L',(W,H)),Image.new('L',(W,H))]
    vis=[Image.new('L',(W,H)),Image.new('L',(W,H))]
    draws=list(map(ImageDraw.Draw,imgs));vdraws=list(map(ImageDraw.Draw,vis))
    for f in board.GetFootprints():
        for q in f.Pads():
            for layer,d,vd in zip((F,B),draws,vdraws):
                if not q.IsOnLayer(layer):continue
                if q.GetNetCode()!=net:
                    for dst,extra in [(d,CLEAR+width/2),(vd,CLEAR+.3)]:
                        shape=p.SHAPE_POLY_SET();q.TransformShapeToPolygon(shape,layer,p.FromMM(extra+.015),p.FromMM(.005),p.ERROR_OUTSIDE)
                        poly(dst,shape)
                # Never drill an open via in an SMT solder land.
                if q.GetAttribute()==p.PAD_ATTRIB_SMD:
                    shape=p.SHAPE_POLY_SET();q.TransformShapeToPolygon(shape,layer,p.FromMM(.35),p.FromMM(.005),p.ERROR_OUTSIDE);poly(vd,shape)
    for t in board.GetTracks():
        if t.GetNetCode()==net:continue
        for layer,d,vd in zip((F,B),draws,vdraws):
            if not t.IsOnLayer(layer):continue
            for dst,extra in [(d,CLEAR+width/2),(vd,CLEAR+.3)]:
                if isinstance(t,p.PCB_VIA):
                    x,y=pixel(xy(t));r=math.ceil((p.ToMM(t.GetWidth(F))/2+extra+.015)/STEP)
                    dst.ellipse((x-r,y-r,x+r,y+r),fill=255)
                else:
                    pts=[pixel((p.ToMM(v.x)-100,p.ToMM(v.y)-100)) for v in (t.GetStart(),t.GetEnd())]
                    w=math.ceil((p.ToMM(t.GetWidth())+2*extra+.03)/STEP)
                    dst.line(pts,fill=255,width=w)
                    r=(w-1)/2
                    for x,y in pts:dst.ellipse((x-r,y-r,x+r,y+r),fill=255)
    for d in draws+vdraws:
        for cx,cy in [(4,4),(36,4),(4,142),(36,156)]:
            x,y=pixel((cx,cy));r=math.ceil((3.3+width/2)/STEP);d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return [im.tobytes() for im in imgs],[im.tobytes() for im in vis]

def allowed(name,x,y):
    # All limits are board-relative millimetres, not electrical value changes.
    if name.endswith('/AF_HP'):
        return y>=104 or (48<=y<=65 and 23.0<=x<=39.0) or (65<=y<=104 and 27.0<=x<=39.2)
    if name.endswith(('AF_LEVEL','VREF_AUDIO')):
        return (y>=104 or (48<=y<=65 and 23.0<=x<=39.0) or (65<=y<=104 and 27.0<=x<=36.7))
    if name=='/3V0_A':return y>=110 or (y>=95 and x>=27.3)
    if name=='/3V0_CLK':return y>=90 and (y>=104 or x>=27.8)
    if name.endswith('/BATT_SW'):return y>=86 and (y>=95 or 8<=x<=20)
    if name.endswith('/3V0_RX'):return y>=103
    if name=='/BATT_PROT_N':return y>=95
    return y>=112

MOVES=[(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)]

def search(board,net,name,width,start,end):
    blocked,vblocked=masks(board,net,width)
    src=pixel(xy(start));dst=pixel(xy(end))
    sl=[i for i,l in enumerate((F,B)) if start.IsOnLayer(l)]
    dl=[i for i,l in enumerate((F,B)) if end.IsOnLayer(l)]
    def valid(x,y,layer):
        xx,yy=x*STEP,y*STEP
        return .5+width/2<=xx<=39.5-width/2 and .5+width/2<=yy<=159.5-width/2 and allowed(name,xx,yy) and not blocked[layer][y*W+x]
    sl=[l for l in sl if valid(*src,l)]
    dl=[l for l in dl if valid(*dst,l)]
    if not sl or not dl:return None
    def heuristic(x,y):
        dx,dy=abs(x-dst[0]),abs(y-dst[1]);return max(dx,dy)+(math.sqrt(2)-1)*min(dx,dy)
    queue=[];cost={};prev={};serial=0
    for layer in sl:
        key=(src[0],src[1],layer);cost[key]=0;heapq.heappush(queue,(heuristic(*src),serial,key));serial+=1
    goal=None;iterations=0;settled=set()
    while queue:
        _,_,cur=heapq.heappop(queue)
        if cur in settled:continue
        settled.add(cur);x,y,layer=cur
        if (x,y)==dst and layer in dl:goal=cur;break
        iterations+=1
        if iterations>900000:break
        g=cost[cur]
        for dx,dy in MOVES:
            nx,ny=x+dx,y+dy
            if not (0<=nx<W and 0<=ny<H) or not valid(nx,ny,layer):continue
            if dx and dy and (not valid(x+dx,y,layer) or not valid(x,y+dy,layer)):continue
            ng=g+(math.sqrt(2) if dx and dy else 1)*(1.015 if layer else 1)
            key=(nx,ny,layer)
            if ng+1e-7<cost.get(key,1e30):
                cost[key]=ng;prev[key]=cur;heapq.heappush(queue,(ng+heuristic(nx,ny),serial,key));serial+=1
        idx=y*W+x
        if not vblocked[0][idx] and not vblocked[1][idx]:
            key=(x,y,1-layer);ng=g+30
            if ng<cost.get(key,1e30):
                cost[key]=ng;prev[key]=cur;heapq.heappush(queue,(ng+heuristic(x,y),serial,key));serial+=1
    if goal is None:return None
    path=[goal]
    while path[-1] in prev:path.append(prev[path[-1]])
    path.reverse();return path

def add_path(board,route,start,end,net,width,identify):
    # Compress only collinear grid segments; preserve deliberate layer crossings.
    simple=[]
    for q in route:
        if len(simple)>1:
            a,z=simple[-2:]
            if a[2]==z[2]==q[2] and (z[0]-a[0])*(q[1]-z[1])==(z[1]-a[1])*(q[0]-z[0]):simple[-1]=q;continue
        simple.append(q)
    def track(a,z,layer):
        if math.dist(a,z)<.0001:return
        t=p.PCB_TRACK(board);t.SetLayer(layer);t.SetNetCode(net);t.SetWidth(p.FromMM(width));t.SetStart(pos(a));t.SetEnd(pos(z));identify(t);board.Add(t)
    track(xy(start),(simple[0][0]*STEP,simple[0][1]*STEP),(F,B)[simple[0][2]])
    for a,z in zip(simple,simple[1:]):
        x,y=a[0]*STEP,a[1]*STEP
        if a[2]!=z[2]:
            v=p.PCB_VIA(board);v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(F,B);v.SetNetCode(net)
            v.SetPosition(pos((x,y)));v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3));identify(v);board.Add(v)
        else:track((x,y),(z[0]*STEP,z[1]*STEP),(F,B)[a[2]])
    track((simple[-1][0]*STEP,simple[-1][1]*STEP),xy(end),(F,B)[simple[-1][2]])
    return [[round(x*STEP,4),round(y*STEP,4),('F.Cu','B.Cu')[l]] for x,y,l in simple]

def complete(board,identify,search_routes=False):
    # Quiet ordinary signals first; charging nets last. Ground planes are filled
    # after signals so they follow completed copper and remain one ground domain.
    pads=collections.defaultdict(list)
    for f in board.GetFootprints():
        for q in f.Pads():
            if q.GetNetCode():pads[q.GetNetCode()].append(q)
    def priority(net):
        name=pads[net][0].GetNetname()
        if name=='/BATT_PROT_N':return 99
        if name.endswith('/AF_LEVEL'):return -2
        if name.endswith('/VREF_AUDIO'):return -1
        if '/05 ' in name:return 0
        if name in ['/3V0_A','/3V0_CLK']:return 1
        return 2
    if not search_routes:
        records=json.loads((Path(__file__).parent/'m7b-route-plan.json').read_text())
        for record in records:
            net=next(n for n,qs in pads.items() if qs[0].GetNetname()==record['net'])
            def endpoint(label):
                if label.startswith('via@'):
                    at=tuple(map(float,label[4:].split(',')))
                    return next(t for t in board.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetCode()==net and math.dist(xy(t),at)<.001)
                ref,num=label.split('.')
                return next(q for f in board.GetFootprints() if f.GetReference()==ref for q in f.Pads() if q.GetNumber()==num)
            a,z=endpoint(record['from']),endpoint(record['to'])
            route=[(round(x/STEP),round(y/STEP),0 if layer=='F.Cu' else 1) for x,y,layer in record['points']]
            add_path(board,route,a,z,net,record['width_mm'],identify)
    else:
        records=[]
        for net in sorted(pads,key=lambda n:(priority(n),pads[n][0].GetNetname())):
            name=pads[net][0].GetNetname()
            if name=='/BATT_PROT_N':continue
            width=.25
            if name in ['/3V0_A','/3V0_CLK']:width=.35
            if name.endswith(('/3V0_RX','/BATT_SW')):width=.4
            if name.endswith(('/USB_5V','/BATT_PROT_P','/BATT_RAW_N','/PROT_D_COMMON')):width=.6
            while True:
                groups=connected_sets(board,pads[net])
                if len(groups)<=1:break
                conn=board.GetConnectivity()
                ends=[]
                for group in groups:
                    joined=group+[p.Cast_to_PCB_VIA(t) for t in conn.GetConnectedItems(group[0]) if t.GetClass()=='PCB_VIA' and t.GetNetCode()==net]
                    ends.append([t for t in joined if allowed(name,*xy(t))])
                pairs=sorted([(math.dist(xy(a),xy(z)),a,z) for i,g in enumerate(ends) for h in ends[i+1:] for a in g for z in h],key=lambda t:t[0])
                solved=False
                for _,a,z in pairs[:20]:
                    route=search(board,net,name,width,a,z)
                    if route is None:continue
                    points=add_path(board,route,a,z,net,width,identify)
                    def label(q):
                        return ('via@'+','.join(str(round(v,3)) for v in xy(q))) if isinstance(q,p.PCB_VIA) else q.GetParentFootprint().GetReference()+'.'+q.GetNumber()
                    records.append({'net':name,'from':label(a),'to':label(z),'width_mm':width,'points':points})
                    print('route',name,records[-1]['from'],records[-1]['to'],flush=True);solved=True;break
                if not solved:
                    p.SaveBoard('build/m7b/assisted-failed.kicad_pcb',board)
                    raise RuntimeError('No permitted corridor for '+name)
        Path('build/m7b/assisted-polylines.json').write_text(json.dumps(records,indent=2)+'\n')
    # Dedicated copper, not a DRC exclusion, on the narrow USB ground lands.
    for f in board.GetFootprints():
        if f.GetReference() in ['J1','U11','U1','C9','U3']:
            for q in f.Pads():
                if q.GetNetname()=='/BATT_PROT_N' and q.GetAttribute()==p.PAD_ATTRIB_SMD:q.SetLocalZoneConnection(p.ZONE_CONNECTION_FULL)
    p.ZONE_FILLER(board).Fill(board.Zones())
    ground=next(n for n,qs in pads.items() if qs[0].GetNetname()=='/BATT_PROT_N')
    # Short local ground drops are checked on both layers. A fitted ground pad
    # may require a via even though its zone-adjacent neighbours are connected.
    for q in pads[ground]:
        if q.IsOnLayer(B):continue
        conn=board.GetConnectivity();conn.Build(board)
        items=conn.GetConnectedItems(q)
        if any(t.GetClass()=='ZONE' and t.GetLayer()==B for t in items):continue
        trace,via=masks(board,ground,.25);sx,sy=xy(q)
        candidate=None
        for radius in [.9,1.1,1.4,1.8,2.2,2.8]:
            for dx,dy in MOVES:
                rr=radius/(math.sqrt(2) if dx and dy else 1);a=(round(sx+dx*rr,1),round(sy+dy*rr,1));x,y=pixel(a)
                if not (6<=x<W-6 and 6<=y<H-6) or via[0][y*W+x] or via[1][y*W+x]:continue
                steps=max(1,math.ceil(math.dist((sx,sy),a)/.05))
                if any(trace[0][pixel((sx+(a[0]-sx)*k/steps,sy+(a[1]-sy)*k/steps))[1]*W+pixel((sx+(a[0]-sx)*k/steps,sy+(a[1]-sy)*k/steps))[0]] for k in range(steps+1)):continue
                candidate=a;break
            if candidate:break
        if candidate:
            t=p.PCB_TRACK(board);t.SetLayer(F);t.SetNetCode(ground);t.SetWidth(p.FromMM(.25));t.SetStart(q.GetPosition());t.SetEnd(pos(candidate));identify(t);board.Add(t)
            v=p.PCB_VIA(board);v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(F,B);v.SetNetCode(ground);v.SetPosition(pos(candidate));v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3));identify(v);board.Add(v)
    p.ZONE_FILLER(board).Fill(board.Zones())
    stitch_ground(board,identify)


def stitch_ground(board,identify):
    """Join actual filled-polygon components with purposeful through stitches.

    Zone objects can contain multiple disconnected outlines. Treat their copper
    outlines separately, then merge through existing pads/vias/explicit ground
    tracks. A stitch is added only when it merges two distinct return components.
    Native DRC independently verifies the result.
    """
    zones=[z for z in board.Zones() if not z.GetIsRuleArea()]
    islands=[]
    for z in zones:
        ps=z.GetFilledPolysList(z.GetLayer())
        islands.extend((z.GetLayer(),ps,i) for i in range(ps.OutlineCount()))
    items=[t for t in board.GetTracks() if t.GetNetname()=='/BATT_PROT_N']
    items += [q for f in board.GetFootprints() for q in f.Pads() if q.GetNetname()=='/BATT_PROT_N']
    parent=list(range(len(islands)+len(items)))
    def root(k):
        while parent[k]!=k:parent[k]=parent[parent[k]];k=parent[k]
        return k
    def join(a,z):parent[root(a)]=root(z)
    def membership(at,layer):
        return [i for i,(l,ps,j) in enumerate(islands) if l==layer and ps.Contains(at,j)]
    endpoints={}
    for k,item in enumerate(items,len(islands)):
        if isinstance(item,p.PAD):
            samples=[item.GetPosition()];layers=[l for l in (F,B) if item.IsOnLayer(l)]
        elif isinstance(item,p.PCB_VIA):samples=[item.GetPosition()];layers=[F,B]
        else:
            a,z=item.GetStart(),item.GetEnd();n=max(1,math.ceil(p.ToMM(item.GetLength())/.2))
            samples=[p.VECTOR2I(round(a.x+(z.x-a.x)*j/n),round(a.y+(z.y-a.y)*j/n)) for j in range(n+1)];layers=[item.GetLayer()]
        for layer in layers:
            for at in samples:
                for i in membership(at,layer):join(k,i)
            for at in [samples[0],samples[-1]]:
                key=(at.x,at.y,layer)
                if key in endpoints:join(k,endpoints[key])
                endpoints[key]=k
    net=items[0].GetNetCode();_,blocked=masks(board,net,.25)
    drilled=[(xy(t),p.ToMM(t.GetDrillValue())/2) for t in board.GetTracks() if isinstance(t,p.PCB_VIA)]
    drilled += [(xy(q),max(p.ToMM(q.GetDrillSize().x),p.ToMM(q.GetDrillSize().y))/2)
                for f in board.GetFootprints() for q in f.Pads() if q.GetDrillSize().x or q.GetDrillSize().y]
    records=[]
    for y in [66.25+.5*k for k in range(186)]:
        for x in [1.0+.25*k for k in range(153)]:
            at=pos((x,y));fl=membership(at,F);bl=membership(at,B)
            if not fl or not bl or root(fl[0])==root(bl[0]):continue
            xx,yy=pixel((x,y));idx=yy*W+xx
            if blocked[0][idx] or blocked[1][idx]:continue
            if any(math.dist((x,y),a)<r+.15+.3 for a,r in drilled):continue
            v=p.PCB_VIA(board);v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(F,B);v.SetNetCode(net)
            v.SetPosition(at);v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3));identify(v);board.Add(v)
            join(fl[0],bl[0]);drilled.append(((x,y),.15));records.append([x,y])
    Path('build/m7b/ground-components.json').write_text(json.dumps([{'node':i,'layer':board.GetLayerName(l),'polygon':j,'root':root(i)} for i,(l,ps,j) in enumerate(islands)],indent=2)+'\n')
    Path('build/m7b/ground-stitches.json').write_text(json.dumps(records,indent=2)+'\n')
    p.ZONE_FILLER(board).Fill(board.Zones())
