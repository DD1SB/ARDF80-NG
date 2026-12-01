"""Upper-enclosure LiYY routing in assembly millimetres; no PCB changes.

The major circular path stays at R109.8. Two tangent R30 inward fillets
replace the local upper closure and continue directly into the enclosure.
Cable ends A/B are the INSIDE jacket stripping stations, not ring exits.
"""
import math


def routing(c, diameter=None):
    d = c['cable_nominal_od_mm'] if diameter is None else diameter
    r, radius = c['cable_centre_radius_mm'], c['entry_bend_centre_radius_mm']
    zring = c['frame_bottom_z_mm']+c['base_floor_mm']+d/math.sqrt(2)
    zend = c['entry_nominal_centre_z_mm']+(d-c['cable_nominal_od_mm'])/math.sqrt(2)
    branches=[];alphas=[];cys=[]
    for side,xend in zip([1,-1],c['entry_end_x_mm']):
        q=abs(xend);alpha=math.asin((radius+q)/(r-radius));cy=(r-radius)*math.cos(alpha)
        branch=[]
        for j in range(161):
            t=j/160;b=alpha-t*(math.pi/2+alpha)
            x=side*(radius+q+radius*math.sin(b));y=cy+radius*math.cos(b)
            smooth=t*t*t*(10-15*t+6*t*t)
            branch.append([x,y,zring+(zend-zring)*smooth])
        branch.append([xend,c['entry_strip_y_mm'],zend])
        branches.append(branch);alphas.append(alpha);cys.append(cy)
    a0,a1=90-math.degrees(alphas[0]),-270+math.degrees(alphas[1])
    circle=[[r*math.cos(math.radians(a0+(a1-a0)*j/420)),r*math.sin(math.radians(a0+(a1-a0)*j/420)),zring] for j in range(421)]
    cable=branches[0][::-1]+circle[1:]+branches[1][1:]
    # Mathematical curvature of the lifted fillet (not polyline corners).
    radii=[];dz=zend-zring
    for alpha in alphas:
        theta=math.pi/2+alpha
        for j in range(1001):
            t=j/1000;b=alpha-theta*t
            v=[-radius*theta*math.cos(b),radius*theta*math.sin(b),dz*30*t*t*(1-t)**2]
            a=[-radius*theta*theta*math.sin(b),-radius*theta*theta*math.cos(b),dz*60*t*(1-t)*(1-2*t)]
            cross=[v[1]*a[2]-v[2]*a[1],v[2]*a[0]-v[0]*a[2],v[0]*a[1]-v[1]*a[0]]
            radii.append(sum(x*x for x in v)**1.5/math.sqrt(sum(x*x for x in cross)))
    # Signed XY magnetic area includes a straight A/B internal closure.
    # Actual per-core splice dressing is not yet fixed: this is a proxy.
    area = abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(cable,cable[1:]+cable[:1])))/2
    report = {'ring_departure_angles_deg':[a0,360+a1],
              'major_circular_arc_deg':a0-a1,
              'major_circle_diameter_mm':2*r,
              'fillet_centre_radius_mm':radius,
              'fillet_minimum_3D_centre_radius_mm':min(radii),
              'fillet_minimum_inside_jacket_radius_mm':min(radii)-d/2,
              'fixed_4D_reference_inside_radius_mm':4*d,
              'enclosure_entry_centres_mm':[[at_y(c,84,s),84,zend] for s in [1,-1]],
              'jacket_stripping_stations_mm':[cable[0],cable[-1]],
              'internal_jacket_length_mm':[radius*math.asin((84-cy)/radius)+cy-c['entry_strip_y_mm'] for cy in cys],
              'closed_XY_area_proxy_mm2':area,
              'area_equivalent_diameter_proxy_mm':2*math.sqrt(area/math.pi),
              'area_change_vs_full_D219p6_circle_percent':100*(area/(math.pi*r*r)-1),
              'area_proxy_status':'DESIGN ASSUMPTION: straight internal A/B closure; exact core splices not laid out'}
    return cable, branches, report


def at_y(c,y,side=1):
    r,R=c['cable_centre_radius_mm'],c['entry_bend_centre_radius_mm']
    q=abs(c['entry_end_x_mm'][0 if side==1 else 1])
    cy=math.sqrt((r-R)**2-(q+R)**2)
    return side*(q+R-math.sqrt(R*R-(y-cy)**2))
