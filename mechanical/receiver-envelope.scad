// ARDF80-NG M6 parametric fit / frame concept. Original geometry CC0.
// Millimetres. Loop plane XY; +Y top/knobs, +Z front/operator.
// PCB F.Cu=Z0, B.Cu=-1.6. This is NOT production enclosure cosmetics.
// Edit JSON + regenerate parameters; components follow the native KiCad board.
include <m6-parameters.scad>
$fn=72;
view="assembly"; // assembly, enclosure, frame, frame_quadrant, splice, cradle, lid, hatch
show_front_lid=false;
show_rear_hatch=false;
show_foil=true;
show_access=true;
show_components=true;
segment=0;
module slab(x,y,z,w,h,d){ translate([x,y,z]) cube([w,h,d]); }
module along_y(x,y,z,d,l){translate([x,y,z]) rotate([-90,0,0]) cylinder(d=d,h=l);}
module rounded_rectangle(w,h,r){offset(r=r) square([w-2*r,h-2*r],center=true);}
module shell_volume(){translate([0,0,rear_z])linear_extrude(height=front_z-rear_z)rounded_rectangle(case_w,case_h,6);}
module access_holes(){
 // PCB-mounted attenuation: threaded M7 bushing, nut/washer outside wall.
 along_y(rv3_x,case_h/2-8,shaft_z,7.5,16);
 // 1mm exterior spotface leaves1.5mm wall, enough nut/washer thread engagement.
 along_y(rv3_x,case_h/2-1,shaft_z,12,5);
 along_y(rv1_x,case_h/2-8,shaft_z,6.8,16);
 // Insulated E-whip feed is clear of top loop/shield by its Z=18 axis.
 along_y(0,case_h/2-8,18,4,16);
 // Headphone axis -X; body lip at X=-48.5, Z7.0, Y=-30.
 translate([-case_w/2-3,-30,7])rotate([0,90,0])cylinder(d=8,h=12);
 // Recessed USB opening admits 12x8mm plug shroud, 3.6mm socket setback.
 slab(25,-case_h/2-4,-2.3,12,10,8);
 // Existing power slide switch: bottom access / removable nonconductive slider.
  slab(-15,-case_h/2-4,0,10,9,6);
  // Paired loop leads through LEFT insulating strut only; headphone exits below.
  translate([-case_w/2-4,35,0])rotate([0,90,0])cylinder(d=5,h=12);
 // Small removable plugs close alignment access, never normal user controls.
 for(p=align_xy)translate([p[0],p[1],front_z-4])cylinder(d=5,h=8);
 translate([vr_xy[0],vr_xy[1],front_z-4])cylinder(d=10.8,h=8);
 // Four common cover/PCB screw axes, M3x55 + captive M3 nuts.
 for(p=mount_xy)translate([p[0],p[1],rear_z-1])cylinder(d=3.6,h=front_z-rear_z+3);
}
module enclosure(){
 color([.72,.78,.86,.35])difference(){
  shell_volume();
  translate([0,0,rear_z+wall])linear_extrude(height=front_z-rear_z)rounded_rectangle(case_w-2*wall,case_h-2*wall,3.5);
  // Separate rear battery hatch; loop/frame is not removed for service.
  slab(-30,-42,rear_z-1,60,84,wall+2);
  // Flush1.5mm flange seat, with a1mm supporting web around the opening.
  slab(-39.3,-51.3,rear_z-.1,78.6,102.6,1.6);
  for(x=[-34,34],y=[-46,46])translate([x,y,rear_z-1])cylinder(d=3.6,h=wall+2);
  access_holes();
 }
 for(p=mount_xy)color([.72,.78,.86])difference(){
  translate([p[0],p[1],rear_z+wall])cylinder(d=6.6,h=-pcb_t-rear_z-wall);
  translate([p[0],p[1],rear_z-1])cylinder(d=3.6,h=-rear_z+2);
  // AF5.5mm M3 nut, 0.3mm lateral allowance. Prototype printing must check fit.
  translate([p[0],p[1],rear_z+3.5])cylinder(d=5.8/cos(30),h=2.8,$fn=6);
 }
 for(x=[-34,34],y=[-46,46])color([.72,.78,.86])difference(){
  translate([x,y,rear_z+wall])cylinder(d=6.6,h=6.5);
  translate([x,y,rear_z])cylinder(d=3.6,h=11);
  translate([x,y,rear_z+5])cylinder(d=5.8/cos(30),h=2.8,$fn=6);
 }
}
module hatch(){
 color([.72,.78,.86])difference(){
  union(){slab(-39,-51,rear_z,78,102,1.5);slab(-29,-41,rear_z+1.5,58,82,1);}
  for(x=[-34,34],y=[-46,46])translate([x,y,rear_z-1])cylinder(d=3.6,h=wall+2);
  for(x=[-17,17])translate([x,0,rear_z-1])cylinder(d=3.6,h=wall+2);
 }
}
module lid(){
 color([.72,.78,.86])difference(){
  translate([0,0,front_z-wall])linear_extrude(height=wall)rounded_rectangle(case_w,case_h,6);
  access_holes();
 }
 for(p=mount_xy)color([.72,.78,.86])difference(){
  translate([p[0],p[1],.2])cylinder(d=6.6,h=front_z-wall-.2);
  translate([p[0],p[1],0])cylinder(d=3.6,h=front_z+1);
 }
}
module frame(){
 color([.7,.75,.85])difference(){
  union(){
   translate([0,0,-loop_depth/2])difference(){cylinder(r=110,h=loop_depth);cylinder(r=loop_inner_r,h=loop_depth+1);}
   // Broader LOCAL inner-flange ears leave solid material around joint holes.
   for(a=[45,135,225,315],z=[-9,7])rotate([0,0,a])slab(100,-12,z,8,24,2);
  }
  // Ten separate indexed grooves; all wire enters/leaves at the keyed comb.
  for(i=[0:9])translate([0,0,(i-4.5)*groove_pitch])rotate_extrude()translate([loop_r,0])circle(d=.8,$fn=12);
  rotate([0,0,exit_angle])slab(104,-2,-7,10,4,14);
  // Open inner relief leaves2mm winding wall +2mm upper/lower flanges.
  translate([0,0,-7])difference(){cylinder(r=108,h=14);cylinder(r=103.9,h=15);}
  // Repeatable quarter registration: two3mm insulating dowels + two nylonM3s.
  for(a=[45,135,225,315])rotate([0,0,a])for(y=[-9,-3.5,3.5,9])translate([104.5,y,-10])cylinder(d=abs(y)==9?3.6:3.4,h=20);
 }
 // Twelve ribs stiffen the relieved C-section without a heavy solid ring.
 for(a=[0:30:330])color([.7,.75,.85])rotate([0,0,a])slab(104,-2.5,-7,4,5,14);
 // Two insulating retaining lips support foil cover/outer clips, no metal ring.
 for(z=[-9,7.5])color([.7,.75,.85])translate([0,0,z])difference(){cylinder(r=loop_outer_r,h=1.5);cylinder(r=110,h=2);}
}
module quadrant(){
 // Four nominal quarters fit a 220mm printer; joint planes at45/135/225/315deg.
 // Dowel-indexed internal splice fits the relieved channel. No foil bridge.
 intersection(){frame();rotate([0,0,45+90*segment])linear_extrude(height=40,center=true)polygon([[0,0],[200,0],[0,200]]);}
}
module splice(){
 color([.7,.75,.85])difference(){
  intersection(){slab(98,-12,-6.6,10,24,13.2);translate([0,0,-6.6])cylinder(r=107.7,h=13.2);}
  for(y=[-9,-3.5,3.5,9])translate([104.5,y,-7])cylinder(d=abs(y)==9?3.6:3.4,h=14);
 }
}
module windings(){
 for(i=[0:9])color(i<6?[.75,.25,.08]:i==6?[.12,.32,.85]:[.85,.65,.1])difference(){
  translate([0,0,(i-4.5)*groove_pitch])rotate_extrude()translate([loop_r,0])circle(d=.6,$fn=12);
  rotate([0,0,exit_angle])slab(103,-1.2,-9,14,2.4,18);
 }
}
module loop_shield(){
 // Foil is applied over the removable NONCONDUCTIVE cover, NEVER bare wire.
 color([.82,.45,.2,.6])translate([0,0,-foil_w/2])rotate([0,0,gap_angle+foil_gap/foil_r*180/PI/2])rotate_extrude(angle=360-foil_gap/foil_r*180/PI)translate([foil_r,0])square([.05,foil_w]);
}
module covers(){
 color([.65,.75,.85,.3])translate([0,0,-7])difference(){cylinder(r=foil_r,h=14);cylinder(r=110.4,h=15);}
}
module struts(){
 for(s=[-1,1])color([.7,.75,.85])difference(){
  hull(){slab(s<0?-51:45,28,-4,6,10,8);slab(s<0?-106:100,33,-4,6,10,8);}
  if(s==-1)translate([-109,35,0])rotate([0,90,0])cylinder(d=4,h=66);
 }
 color([.7,.75,.85])slab(-5,-104,-3,10,53,6);
}
module cradle(){
 // Insulated factory-tabbed 18650 pack. No moving electrical contacts.
 color([.55,.65,.8])difference(){
  slab(-12.5,-38,battery_z-12.5,25,76,23);
  along_y(0,-34,battery_z,20,68);
  // Contact opening for B.Cu RT1 and electrically insulating thermal pad.
  slab(-5,-7,-6,10,14,9);
 }
 // Retention is a removable padded cap/strap at each END, clear of RT1 patch.
 for(y=[-29,27])color([.55,.65,.8])difference(){
  slab(-12.5,y,-5,25,2,2.5);along_y(0,y-1,battery_z,19.4,4);
 }
 // Two captive-nut ears fix cradle to removable hatch; no conductive cell contact.
 for(s=[-1,1])color([.55,.65,.8])difference(){
  slab(s<0?-22:12,-5,-25.5,10,10,5.8);
  translate([s*17,0,-30])cylinder(d=3.6,h=12);
  translate([s*17,0,-22.4])cylinder(d=5.8/cos(30),h=2.9,$fn=6);
 }
}
module board(){
 color([.1,.4,.17])difference(){
  // Conservative rectangle here; exact clipped outline is in the native STEP.
  slab(-board_w/2,-board_h/2,-pcb_t,board_w,board_h,pcb_t);
  for(p=mount_xy)translate([p[0],p[1],-pcb_t-.1])cylinder(d=3.2,h=pcb_t+.2);
 }
 if(show_components)for(c=component_envelopes)if(!c[3] && c[2][2]>0)color([.3,.3,.32,.5])translate(c[1])cube(c[2]);
 // Conservative body envelope for the manufacturer-derived dual pot.
 color([.6,.6,.62])along_y(rv3_x,rv3_front_y-11.5,shaft_z,17,11.5);
 color([.55,.55,.6])along_y(rv3_x,rv3_front_y,shaft_z,7,6.5);
 color([.55,.55,.6])along_y(rv3_x,rv3_front_y+6.5,shaft_z,6,13.5);
 color([.1,.1,.12])along_y(rv3_x,62,shaft_z,18,12);
 // Original PTV09A-4020U rear mounting, captive printed carrier / DC-only J5.
 color([.1,.1,.12])slab(rv1_x-5.7,rv1_y-6.8,shaft_z-5.7,11.4,6.8,11.4);
 color([.55,.55,.6])along_y(rv1_x,rv1_y,shaft_z,6,20);
 color([.1,.1,.12])along_y(rv1_x,63.5,shaft_z,18,12);
 // Carrier surrounds body only; shaft supports/lead terminals do not bear knob force.
 color([.65,.75,.85,.6])difference(){
  slab(rv1_x-7.2,rv1_y-8.3,shaft_z-7.2,14.4,9.8,14.4);
  slab(rv1_x-6,rv1_y-7.1,shaft_z-6,12,7.4,12);
  along_y(rv1_x,rv1_y-9,shaft_z,6.8,12);
 }
 color([.1,.1,.12])slab(vr_xy[0]-3.5,vr_xy[1]-3.5,0,7,7,7);
 color([.1,.1,.12])slab(vr_xy[0]-2,vr_xy[1]-2,7,4,4,5.5);
 color([.8,.8,.85,.6])translate([vr_xy[0],vr_xy[1],12.6])cylinder(d=10,h=front_z-12.1); //no rest preload
 // Critical connector envelopes and real access axes.
 color([.1,.1,.12])slab(-44.5,-34.1,0,14,8.2,12.5);
 color([.5,.5,.5])translate([-48.5,-30,7])rotate([0,90,0])cylinder(d=6,h=4);
 color([.5,.5,.5])slab(26.53,-50.2,0,8.94,7.35,3.31);
 // NTC .9mm body + compliant electrically insulating 1.5mm pad, compressed1.1mm.
 color([.12,.12,.12])slab(-1,-.6,-2.5,2,1.2,.9);
 color([.2,.6,.7])slab(-2,-2,-3.6,4,4,1.1);
}
module access_envelopes(){
 // Green: actual plug shroud sweep, kept clear of frame/struts.
 color([.1,.8,.3,.3])translate([-74,-30,7])rotate([0,90,0])cylinder(d=10,h=25.5);
 color([.1,.8,.3,.3])slab(25,-82,-2.3,12,28,8);
 for(p=align_xy)color([.1,.8,.3,.2])translate([p[0],p[1],11])cylinder(d=4,h=40);
}
module assembly(){
 frame();windings();covers();if(show_foil)loop_shield();struts();enclosure();if(show_front_lid)lid();if(show_rear_hatch)hatch();
 for(a=[45,135,225,315])rotate([0,0,a])splice();
 board();cradle();color([.28,.5,.28])along_y(0,-battery_l/2,battery_z,battery_d,battery_l);
 // Insulated flexible 210mm E-whip: Z18 keeps it in front of loop/frame and gap.
 color([.9,.55,.1])along_y(0,54,18,1.5,210);
 if(show_access)access_envelopes();
}
if(view=="frame")frame();else if(view=="frame_quadrant")quadrant();else if(view=="splice")splice();else if(view=="enclosure")enclosure();else if(view=="lid")lid();else if(view=="cradle")cradle();else if(view=="hatch")hatch();else assembly();
