// Corrected M6 fit concept: the47x168x33mm body is the HAND GRIP.
// Original parametric geometry CC0. Not production enclosure cosmetics.
// Local electronics coordinates: PCB planeXY, +Y long axis, F.CuZ0.
// Assembly: roll the COMPLETE body -90deg about its longitudinal centreline.
// Loop stays inXY; rotary shafts become+Z and thumb/V-R faces-X.
include <m6-parameters.scad>
include <j7-pj324m0.scad>
include <antenna-fdm-parameters.scad>
$fn=72;
view="assembly";
show_front_lid=false; show_rear_hatch=false; show_foil=true;
show_components=true; show_whip=true; segment=0;
// Validation volumes are independent of physical receiver parts.
show_clearances=false;
show_service_access=false;
show_cable_envelopes=false;
show_alignment_guides=false;
show_access=false; //legacy shortcut for plug/tool envelopes
body_roll_deg=-90;
body_axis_z=(rear_z+front_z)/2; //retain the enclosure centre atX0/Z9.5
// Local component-side service cover, near J4; all seven leads share this port.
winding_exit_local=[-5.73,79,26];
winding_exit_d=5.6;
winding_wire_d=0.6;
winding_bend_r=2.5;
winding_service_reserve=3;
include <winding-leads.scad>
// Optional preview guide only; never called by a physical part export.
include <antenna-build-view.scad>
module roll_body(){
 translate([0,0,body_axis_z])rotate([0,body_roll_deg,0])
 translate([0,0,-body_axis_z])children();
}
module slab(x,y,z,w,h,d){translate([x,y,z])cube([w,h,d]);}
module along_y(x,y,z,d,l){translate([x,y,z])rotate([-90,0,0])cylinder(d=d,h=l);}
module along_x(x,y,z,d,l){translate([x,y,z])rotate([0,90,0])cylinder(d=d,h=l);}
module rounded_rectangle(w,h,r){offset(r=r)square([w-2*r,h-2*r],center=true);}
module shell_volume(){translate([0,0,rear_z])linear_extrude(height=front_z-rear_z)rounded_rectangle(case_w,case_h,5);}
module access_holes(){
 // Identical M7x.75 bushings, commonX/Z axis, vertically26mm apart.
 for(q=pot_axes){along_x(case_w/2-8,q[1],q[2],8.5,16);along_x(case_w/2-1,q[1],q[2],12,5);}
 // Side/thumb button is off board in captive insulated carrier, no rest preload.
 translate([vr_c[0],vr_c[1],front_z-4])cylinder(d=10.8,h=8);
 // PJ-324M0 barrel is protected GND; foil is isolated to preserve TP4's sole bond.
 jack_panel_cuts();
 slab(case_w/2-7,usb_xy[1]-6,-2.3,12,12,8);
 slab(case_w/2-7,power_xy[1]-5,0,12,10,5); //existing recessed power/service slide
 along_y(12,case_h/2-8,18,4,16); //insulated flexible E-whip base
 // Rounded upper cover exit: three labelled pairs plus insulated shield return.
 translate([winding_exit_local[0],winding_exit_local[1],front_z-wall-1])cylinder(d=winding_exit_d,h=wall+2);
 translate([winding_exit_local[0],winding_exit_local[1],front_z-.5])cylinder(d1=winding_exit_d,d2=winding_exit_d+1,h=.6);
 translate([winding_exit_local[0],winding_exit_local[1],front_z-wall-.1])cylinder(d1=winding_exit_d+1,d2=winding_exit_d,h=.6);
 for(q=align_xy)translate([q[0],q[1],front_z-4])cylinder(d=5,h=8);
 for(s=[-1,1],t=[-1,1])along_x(s<0?-case_w/2-5:case_w/2-7,t*66,12,3.6,12);
 for(q=mount_xy)translate([q[0],q[1],rear_z-1])cylinder(d=3.6,h=front_z-rear_z+3);
}
module enclosure(){
 color([.72,.78,.86,.3])difference(){
  union(){difference(){
   shell_volume();
   translate([0,0,rear_z+wall])linear_extrude(height=front_z-rear_z)rounded_rectangle(case_w-2*wall,case_h-2*wall,2.5);
  }jack_panel_support();}
  access_holes();
 }
 // Rear boss height fixesPCB atZ=-1.6; independent front battery hatch.
 for(q=mount_xy)color([.72,.78,.86])difference(){
  translate([q[0],q[1],rear_z+wall])cylinder(d=6.6,h=-pcb_t-rear_z-wall);
  translate([q[0],q[1],rear_z-1])cylinder(d=3.6,h=-rear_z+2);
 }
}
module lid(){ //front service cover; hatch removescell without knobs/loop removal
 color([.72,.78,.86])difference(){
  union(){
   translate([0,0,front_z-wall])linear_extrude(height=wall)rounded_rectangle(case_w,case_h,5);
   // Insulating compression stops above all four PCB mounting holes.
   // One shared fastener crosses the hatch flange; the other three retain
   // the PCB while that fastener is removed for battery service.
   for(q=mount_xy)translate([q[0],q[1],.2])cylinder(d=6.6,h=front_z-wall-.2);
  }
  slab(-13,battery_c[1]-36,front_z-4,26,72,8);
  slab(-17.3,battery_c[1]-40.3,front_z-1.6,34.6,80.6,3);
  for(x=[-15.25,15.25],y=[battery_c[1]-36,battery_c[1]+36])translate([x,y,front_z-4])cylinder(d=2.2,h=8);
  access_holes();
 }
}
module hatch(){
 color([.72,.78,.86])difference(){
  union(){slab(-17,battery_c[1]-40,front_z-1.5,34,80,1.5);slab(-12.7,battery_c[1]-35.7,front_z-wall,25.4,71.4,1);}
  for(x=[-15.25,15.25],y=[battery_c[1]-36,battery_c[1]+36])translate([x,y,front_z-wall-1])cylinder(d=2.2,h=wall+2);
  for(q=align_xy)translate([q[0],q[1],front_z-4])cylinder(d=5,h=8);
  for(q=mount_xy)translate([q[0],q[1],front_z-wall-1])cylinder(d=3.6,h=wall+2);
 }
}
module rear_cover(){
 color([.72,.78,.86])difference(){
  translate([0,0,rear_z])linear_extrude(height=wall)rounded_rectangle(case_w,case_h,5);
  for(q=mount_xy)translate([q[0],q[1],rear_z-1])cylinder(d=3.6,h=wall+2);
 }
}
module frame(){
 // Every layer is contained in the layer below: flat base, vertical walls,
 // through holes and TOP-open subtractive grooves/tray. No bridges or roofs.
 color([.7,.75,.85])union(){
  // Resolve outlines/holes and the groove-band union in 2D first. Only two
  // 3D cuts are needed, avoiding a separate CGAL boolean for each groove.
  difference(){
   translate([0,0,fdm_bottom])linear_extrude(height=fdm_height)fdm_base_outline();
   translate([0,0,fdm_top-fdm_groove_d])linear_extrude(height=fdm_groove_d+1)
    union(){for(i=[0:9])fdm_groove(i);}
   fdm_open_exit();
  }
  // Resolve upper-wall voids in 2D first; original groove plane is untouched.
  translate([0,0,fdm_top])linear_extrude(height=fdm_wall_rise)fdm_structural_wall_outline();
 }
}
module fdm_structural_wall_outline(){
 difference(){
   // Continue every base hole through raised walls, including the fallback
   // holes that reach the inner edge; never grow a wall above an open bore.
   intersection(){fdm_side_walls();fdm_base_outline();}
   union(){for(i=[0:9])fdm_groove(i);}
   // Match the original chamfered mouth, not its narrower tray floor: a
   // wall across the 0.4 chamfer would create an unsupported 0.4 ledge.
   rotate(exit_angle)translate([fdm_id_r-1,-fdm_exit_w/2-fdm_exit_chamfer])
    square([fdm_od_r-fdm_id_r+2,fdm_exit_w+2*fdm_exit_chamfer]);
 }
}
module fdm_side_walls(){
 union(){
  difference(){circle(r=fdm_od_r,$fn=720);circle(r=fdm_od_r-fdm_wall_t,$fn=720);}
  difference(){fdm_inner_wall_outer_outline();circle(r=fdm_id_r,$fn=720);}
 }
}
module fdm_inner_wall_outer_outline(){
 // Reinforce only the upper inner land at fallback joints. No groove, wire
 // or base moves. The 1.1 wall leaves >=0.96 beside the existing bolt bores.
 union(){
  circle(r=fdm_id_r+fdm_wall_t,$fn=720);
  for(a=[45,135,225,315])rotate(a)intersection(){
   circle(r=fdm_id_r+fdm_joint_wall_t,$fn=720);
   polygon([[0,0],[120*cos(fdm_joint_wall_half_a),-120*sin(fdm_joint_wall_half_a)],
    [120*cos(fdm_joint_wall_half_a),120*sin(fdm_joint_wall_half_a)]]);
  }
 }
}
module fdm_base_outline(){
 difference(){
  fdm_footprint();
  for(a=[65,115,245,295])rotate(a)translate([104.5,0])circle(d=3.6);
  for(a=[45,135,225,315])rotate(a)for(y=[-9,-3.5,3.5,9])translate([fdm_joint_r,y])circle(d=abs(y)==9?3.6:3.4);
 }
}
module fdm_tray_outline(){
 rotate(exit_angle)translate([fdm_id_r-1,-fdm_exit_w/2])square([fdm_od_r-fdm_id_r+2,fdm_exit_w]);
}
module fdm_footprint(){
 union(){
  difference(){circle(r=fdm_od_r,$fn=720);circle(r=fdm_id_r,$fn=720);}
  // Quarter fallback ears are flat, integral and wholly inside the OD.
  for(a=[45,135,225,315])rotate(a)translate([fdm_ear_r,-12])square([8,24]);
 }
}
module fdm_holes(z,h){
 for(a=[65,115,245,295])rotate([0,0,a])translate([104.5,0,z])cylinder(d=3.6,h=h);
 for(a=[45,135,225,315])rotate([0,0,a])for(y=[-9,-3.5,3.5,9])
  translate([fdm_joint_r,y,z])cylinder(d=abs(y)==9?3.6:3.4,h=h);
}
module fdm_groove(i){
 if(i<5)difference(){circle(r=fdm_radii[i]+fdm_groove_w/2,$fn=720);circle(r=fdm_radii[i]-fdm_groove_w/2,$fn=720);}
 else difference(){
  offset(delta=-(i-5)*fdm_pitch+fdm_groove_w/2)polygon(fdm_g6_outline);
  offset(delta=-(i-5)*fdm_pitch-fdm_groove_w/2)polygon(fdm_g6_outline);
 }
}
module fdm_open_exit(){
 // An open radial tray, with 45-degree top-edge chamfers. A separately
 // printed flat cover is fitted AFTER winding; there is no integral tunnel.
 rotate([0,0,exit_angle]){
  slab(fdm_id_r-1,-fdm_exit_w/2,fdm_top-fdm_exit_d,fdm_od_r-fdm_id_r+2,fdm_exit_w,fdm_exit_d+fdm_wall_rise+1);
  hull(){
   slab(fdm_id_r-1,-fdm_exit_w/2,fdm_top-fdm_exit_chamfer,fdm_od_r-fdm_id_r+2,fdm_exit_w,.001);
   slab(fdm_id_r-1,-fdm_exit_w/2-fdm_exit_chamfer,fdm_top,fdm_od_r-fdm_id_r+2,fdm_exit_w+2*fdm_exit_chamfer,.001);
  }
 }
}
module quadrant(){
 // Fallback only. Full 228mm ring is preferred on the QIDI Q2 280mm bed.
 // Joint planes remain45/135/225/315deg; flat splice now mounts underneath.
 intersection(){frame();rotate([0,0,45+90*segment])linear_extrude(height=40,center=true)polygon([[0,0],[200,0],[0,200]]);}
}
module splice(){
 color([.7,.75,.85])difference(){
  slab(fdm_ear_r,-12,fdm_bottom-fdm_splice_t,8,24,fdm_splice_t);
  for(y=[-9,-3.5,3.5,9])translate([fdm_joint_r,y,fdm_bottom-fdm_splice_t-1])cylinder(d=abs(y)==9?3.6:3.4,h=fdm_splice_t+2);
 }
}
module windings(){
 for(i=[0:9])color(i<6?[.84,.22,.06]:i==6?[.04,.30,.9]:[.56,.14,.73])cable_tube(fdm_turn_paths[i],fdm_wire_d);
 for(i=[0:6])color(i<5?[.84,.22,.06]:[.56,.14,.73])cable_tube(fdm_crossovers[i],fdm_wire_d);
}
module loop_shield(){
 // Three accessible flat/developable faces: insulated top, outside, underside.
 // Single continuous U-section strip; only one 6mm tangential gap at +Y.
 color([.82,.45,.2,.6])difference(){
  union(){
   translate([0,0,fdm_cover_top])linear_extrude(height=fdm_foil_t)difference(){circle(r=fdm_od_r,$fn=720);circle(r=fdm_id_r,$fn=720);}
   translate([0,0,fdm_bottom-fdm_foil_t])linear_extrude(height=fdm_foil_t)difference(){circle(r=fdm_od_r+fdm_foil_t,$fn=720);circle(r=fdm_id_r,$fn=720);}
   translate([0,0,fdm_bottom])linear_extrude(height=fdm_cover_top-fdm_bottom+fdm_foil_t)difference(){circle(r=fdm_od_r+fdm_foil_t,$fn=720);circle(r=fdm_od_r,$fn=720);}
  }
  rotate([0,0,gap_angle-90])slab(-foil_gap/2,0,fdm_bottom-1,foil_gap,fdm_od_r+2,fdm_cover_top-fdm_bottom+2);
  // Insulating mounting fasteners can pass through; no extra physical bond.
  for(a=[65,115,245,295])rotate([0,0,a])translate([104.5,0,fdm_bottom-1])cylinder(d=3.6,h=fdm_cover_top-fdm_bottom+2);
 }
}
module covers(){
 // Structural insulating lid: print smooth foil face DOWN, lips/collars UP.
 // No snap tabs or printed roofs. Bond overlapping lips after winding tests.
 color([.15,.7,.65,.3])difference(){
  union(){
   translate([0,0,fdm_carrier_top])linear_extrude(height=fdm_cover_t)difference(){circle(r=fdm_od_r,$fn=720);circle(r=fdm_id_r,$fn=720);}
   difference(){
    translate([0,0,fdm_carrier_top-fdm_lip_d])linear_extrude(height=fdm_lip_d)union(){
     difference(){circle(r=fdm_od_r-fdm_wall_t-fdm_bond_gap,$fn=720);circle(r=fdm_od_r-fdm_wall_t-fdm_bond_gap-fdm_lip_t,$fn=720);}
     // Exact normal offset follows local joint reinforcement and retains
     // the 0.2 glue space at the transitions as well as the circular spans.
     difference(){offset(delta=fdm_bond_gap+fdm_lip_t)fdm_inner_wall_outer_outline();offset(delta=fdm_bond_gap)fdm_inner_wall_outer_outline();}
    }
    // Full lead opening retained beneath the lid; no lip across the tray.
    rotate([0,0,exit_angle])slab(fdm_id_r-1,-fdm_exit_w/2-fdm_exit_chamfer,fdm_top-1,fdm_od_r-fdm_id_r+2,fdm_exit_w+2*fdm_exit_chamfer,fdm_wall_rise+2);
   }
   // Assembly-only compression supports at the four original body bolt axes.
   // Installed after wire checks; collar feet overlap a groove edge by 0.1mm
   // but stay 0.2mm above the 0.4mm preview conductor, so do not pinch it.
   for(a=[65,115,245,295])rotate([0,0,a])translate([104.5,0,fdm_top])cylinder(d=fdm_collar_d,h=fdm_wall_rise);
   // Four broad keepers rest on groove webs, limiting wire lift without
   // squeezing enamel. Printed UP from the lid, never bridged over grooves.
   for(a=fdm_keeper_angles)rotate([0,0,a])
    // Start within the lip, away from exact tangency to its circular edge;
    // this avoids zero-area facets at the four cardinal keeper junctions.
    slab(fdm_id_r+fdm_wall_t+2*fdm_bond_gap,-fdm_keeper_w/2,fdm_top,
     fdm_od_r-fdm_id_r-2*fdm_wall_t-3*fdm_bond_gap,fdm_keeper_w,fdm_wall_rise);
  }
  for(a=[65,115,245,295])rotate([0,0,a])translate([104.5,0,fdm_top-1])cylinder(d=3.6,h=fdm_wall_rise+fdm_cover_t+2);
 }
}

module struts(){
 // Fixed frame ends; body-side tabs/holes follow the rigid longitudinal roll.
 // The attachment interface adapts; no electronics part moves independently.
 // Travel outside the rolled case before descending/rising to the frame.
 // Lower +Z fork doglegs towardY-54 to clear the upward USB plug envelope.
 for(s=[-1,1],t=[-1,1])let(
  bridge_y=s>0&&t<0?-54:t*66,
  tab_z=s>0?body_axis_z+case_w/2:body_axis_z-case_w/2-4,
  inner_x=body_axis_z-15,
  outer_x=s>0?(front_z-rear_z)/2+2:-(front_z-rear_z)/2-6
 )color([.7,.75,.85])difference(){
  union(){
   hull(){roll_body()slab(s<0?-case_w/2-4:case_w/2,t*66-4,9,4,8,6);slab(inner_x,bridge_y-4,tab_z,6,8,4);}
   hull(){slab(inner_x,bridge_y-4,tab_z,6,8,4);slab(outer_x,bridge_y-4,tab_z,4,8,4);}
   intersection(){
    // Keep ALL body tabs, hole axes and frame pads at their existing locations.
    // Positive-Z fork descends inside the widened frame's clear aperture,
    // then approaches below its Z3 mating face. This avoids new interference.
    if(s>0)union(){
     hull(){slab(outer_x,bridge_y-4,tab_z,4,8,4);slab(26,t*80-4,-3,6,8,6);}
     hull(){slab(26,t*80-4,-3,6,8,6);slab(39,t*97-5,-3,8,10,6);}
    }else hull(){slab(outer_x,bridge_y-4,tab_z,4,8,4);slab(-47,t*97-5,-3,8,10,6);}
    translate([0,0,-case_w])cylinder(r=108.3,h=2*case_w);
   }
  }
  roll_body()along_x(s<0?-case_w/2-5:case_w/2-1,t*66,12,3.6,6);
  translate([s*104.5*cos(65),t*104.5*sin(65),-4])cylinder(d=3.6,h=8);
 }
}
module cradle(){
 color([.55,.65,.8])difference(){
  slab(-battery_bay[0]/2,battery_c[1]-battery_bay[1]/2,2.6,battery_bay[0],battery_bay[1],11.4);
  // Open-ended saddle: separate central end stops leave 2mm foam space.
  along_y(0,battery_c[1]-battery_bay[1]/2-.1,battery_c[2],19.6,battery_bay[1]+.2);
  slab(-5,ntc_xy[1]-5,2,10,10,14);
  // Clear the fixed RV2 body as well as its screwdriver; pocket moves only.
  slab(-20,-.6,2.5,10.91,6.2,11.6);
  //RV2 access notches theupper cradle end, clear of thecell.
  for(q=align_xy)translate([q[0],q[1],2])cylinder(d=5,h=28); //thermal pad pressure window
  jack_body_clearance(); //only the new jack's lower cradle corner is relieved
 }
 // Insulating hard stops act near the cell centre, away from the J7 corner.
 for(y=[battery_c[1]-battery_bay[1]/2-1,battery_c[1]+battery_bay[1]/2])
  color([.55,.65,.8])difference(){
   union(){
    along_y(0,y,battery_c[2],14,1);
    // Floor ties and centre stems attach the stops to the removable saddle.
    slab(-12,y,2.6,24,1,1);slab(-3,y,3.1,6,1,3.1);
   }
   jack_body_clearance();slab(-20,-.6,2.5,10.91,6.2,11.6);
  }
 // Removable padded clamp bridges at ends; fasten to frontcover, no cell contact.
 for(y=[battery_c[1]-27,battery_c[1]+27])color([.55,.65,.8])difference(){
  slab(-12,y-1,14,24,2,9.2);along_y(0,y-2,battery_c[2],19.6,4);
 }
}
// Existing padded retention represented explicitly; closed-cell dielectric foam.
// Nominal 2mm end pads compress for cell/tabs/wrap and positional tolerance.
// clearance is a validation-only erosion to exclude intended touching surfaces.
module battery_foam(clearance=0){
 end_t=(battery_bay[1]-battery_l)/2;
 for(y=[battery_c[1]-battery_bay[1]/2,battery_c[1]+battery_l/2])
  color([.18,.2,.23])along_y(0,y+clearance,battery_c[2],14-2*clearance,end_t-2*clearance);
 for(y=[battery_c[1]-27,battery_c[1]+27])color([.18,.2,.23])intersection(){
  difference(){along_y(0,y-1+clearance,battery_c[2],19.6-2*clearance,2-2*clearance);along_y(0,y-1.1,battery_c[2],battery_d+2*clearance,2.2);}
  slab(-12,y-1,battery_c[2],24,2,10);
 }
}
module panel_button(){
 // Original TL2230 OA in removable nonconductive side carrier, wires toJ10.
 color([.65,.75,.85])translate([vr_c[0],vr_c[1],vr_body_z])difference(){
  slab(-5.5,-5.5,0,11,11,11);slab(-3.8,-3.8,-.1,7.6,7.6,11.2);
 }
 color([.1,.1,.12])slab(vr_c[0]-3.5,vr_c[1]-3.5,vr_body_z,7,7,7);
 color([.1,.1,.12])slab(vr_c[0]-2,vr_c[1]-2,vr_body_z+7,4,4,5.5);
 color([.8,.8,.85])translate([vr_c[0],vr_c[1],vr_body_z+12.6])cylinder(d=10,h=1.4);
}
module board(){
 color([.1,.4,.17])difference(){
  slab(-board_w/2,-board_h/2,-pcb_t,board_w,board_h,pcb_t);
  for(q=mount_xy)translate([q[0],q[1],-pcb_t-.1])cylinder(d=3.2,h=pcb_t+.2);
 }
 if(show_components)for(c=component_envelopes)if(!c[3]&&c[2][2]>0)color([.3,.3,.32,.5])translate(c[1])cube(c[2]);
 for(i=[0:1]){q=pot_axes[i];
  color([.6,.6,.62])along_x(q[0]-pot_depths[i],q[1],q[2],17,pot_depths[i]);
  color([.55,.55,.6])along_x(q[0],q[1],q[2],7,6.5);
  color([.55,.55,.6])along_x(q[0]+6.5,q[1],q[2],6,13.5);
  color([.1,.1,.12])along_x(q[0]+12,q[1],q[2],18,12); //8mmshaft engagement
 }
 headphone_jack();
 color([.5,.5,.5])slab(usb_xy[0]-4,usb_xy[1]-4.47,0,7.35,8.94,3.31);
 color([.1,.1,.12])slab(power_xy[0]-1.25,power_xy[1]-3.25,0,2.5,6.5,3.5);
 color([.12,.12,.12])slab(ntc_xy[0]-1,ntc_xy[1]-.6,0,2,1.2,.9);
 color([.2,.6,.7])slab(ntc_xy[0]-2,ntc_xy[1]-2,.9,4,4,2.6);
}
module connector_clearances(){
 // Representative25mmheadphoneplug lower-left and28mmUSB lower-right.
 color([.1,.8,.3,.3])along_x(jack_panel_outer_x-27,jack_xy[1],jack_axis_z,10,25);
 color([.1,.8,.3,.3])slab(case_w/2,usb_xy[1]-6,-2.3,28,12,8);
}
module alignment_guides(){
 for(q=align_xy)color([.1,.8,.3,.2])translate([q[0],q[1],11])cylinder(d=4,h=30);
}
module service_access(){
 jack_service_access();
 // Battery lift through the component-side hatch; guide only, not a part.
 color([.2,.6,1,.2])hull(){
  along_y(battery_c[0],battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);
  along_y(battery_c[0],battery_c[1]-battery_l/2,battery_c[2]+40,battery_d,battery_l);
 }
}
module access_envelopes(){connector_clearances();alignment_guides();}
function unit_vec(v)=v/norm(v);
function cable_tangent(p,i)=i==0?unit_vec(p[1]-p[0]):i==len(p)-1?unit_vec(p[i]-p[i-1]):unit_vec(unit_vec(p[i]-p[i-1])+unit_vec(p[i+1]-p[i]));
module cable_tube(points,d){
 // Closed swept mesh avoids hundreds of overlapping helper spheres.
 n=12;last=len(points)-1;
 rings=[for(i=[0:last],k=[0:n-1])let(
  t=cable_tangent(points,i),a=unit_vec(cross(t,[0,0,1])),b=cross(t,a)
 )points[i]+d/2*(cos(k*360/n)*a+sin(k*360/n)*b)];
 vertices=concat(rings,[points[0],points[last]]);
 faces=concat([for(k=[0:n-1])[(last+1)*n,k,(k+1)%n]],
  [for(i=[0:last-1],k=[0:n-1],triangle=[0:1])triangle==0?
   [i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n]:
   [i*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n]],
  [for(k=[0:n-1])[(last+1)*n+1,last*n+(k+1)%n,last*n+k]]);
 polyhedron(points=vertices,faces=faces,convexity=4);
}
module winding_leads(){
 // Real insulated conductors, always present. Pair order and dots stay fixed.
 for(i=[0:6])color(winding_lead_colors[i])cable_tube(winding_lead_paths[i],winding_wire_d);
}
module cable_envelopes(){
 for(i=[0:6])color([.8,.3,.8,.25])cable_tube(winding_lead_paths[i],winding_wire_d+1);
}
module electronics_assembly(){
 enclosure();
 if(show_front_lid)lid();if(show_rear_hatch)hatch();
 board();cradle();battery_foam();panel_button();
 if(show_foil)jack_foil_patch();
 color([.28,.5,.28])along_y(battery_c[0],battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);
 if(show_whip)color([.9,.55,.1])along_y(12,case_h/2,18,1.5,210); //ahead of frameZ+/-9
}
module assembly(){
 frame();windings();covers();if(show_foil)loop_shield();struts();
 if(show_fallback_splices)for(a=[45,135,225,315])rotate([0,0,a])splice();
 roll_body()electronics_assembly();
 winding_leads();
 if(show_clearances||show_access)roll_body()connector_clearances();
 if(show_service_access)roll_body()service_access();
 if(show_alignment_guides||show_access)roll_body()alignment_guides();
 if(show_clearances)roll_body()color([1,.4,.1,.15])jack_foil_keepout();
 if(show_cable_envelopes)cable_envelopes();
}
// Physical part selections take priority over every build/debug flag.
show_fallback_splices=false;
if(view=="frame"||view=="winding_carrier")translate([0,0,-fdm_bottom])frame();else if(view=="frame_quadrant")translate([0,0,-fdm_bottom])quadrant();else if(view=="splice")translate([0,0,-fdm_bottom+fdm_splice_t])splice();else if(view=="antenna_cover")translate([0,0,fdm_cover_top])rotate([180,0,0])covers();else if(view=="enclosure")enclosure();else if(view=="lid")lid();else if(view=="cradle")cradle();else if(view=="hatch")hatch();else if(view=="rear_cover")rear_cover();else if(view=="antenna_build"||build_view)antenna_build_view();else assembly();
