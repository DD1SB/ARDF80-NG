// Corrected M6 fit concept: the47x168x33mm body is the HAND GRIP.
// Original parametric geometry CC0. Not production enclosure cosmetics.
// Loop and PCB planeXY, +Y top; F.CuZ0. Both rotary axes+X on ONE
// narrow longitudinal primary control face. Adjacent +Z face is thumb/V-R.
include <m6-parameters.scad>
$fn=72;
view="assembly";
show_front_lid=false; show_rear_hatch=false; show_foil=true;
show_access=true; show_components=true; show_whip=true; segment=0;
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
 // Left lower headphone exit: NC sleeve must never touch grounded enclosure foil.
 along_x(-case_w/2-4,jack_xy[1],7,8,12);
 slab(case_w/2-7,usb_xy[1]-6,-2.3,12,12,8);
 slab(case_w/2-7,power_xy[1]-5,0,12,10,5); //existing recessed power/service slide
 along_y(12,case_h/2-8,18,4,16); //insulated flexible E-whip base
 // Left-upper paired RF/winding harness to110degree keyed exit comb.
 along_x(-case_w/2-4,72,0,5,12);
 for(q=align_xy)translate([q[0],q[1],front_z-4])cylinder(d=5,h=8);
 for(s=[-1,1],t=[-1,1])along_x(s<0?-case_w/2-5:case_w/2-7,t*66,12,3.6,12);
 for(q=mount_xy)translate([q[0],q[1],rear_z-1])cylinder(d=3.6,h=front_z-rear_z+3);
}
module enclosure(){
 color([.72,.78,.86,.3])difference(){
  shell_volume();
  translate([0,0,rear_z+wall])linear_extrude(height=front_z-rear_z)rounded_rectangle(case_w-2*wall,case_h-2*wall,2.5);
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
 // Four inner insulated attachment ears at65/115/245/295degrees; all stay
 // insideR108.3, clear of winding grooves atR109.4..110.2.
 for(a=[65,115,245,295])color([.7,.75,.85])rotate([0,0,a])difference(){
  slab(100,-4,-3,8.3,8,6);translate([104.5,0,-4])cylinder(d=3.6,h=8);
 }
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
 // Four nonconductive forks with removable body tabs andnylonM3 frame clamps.
 for(s=[-1,1],t=[-1,1])color([.7,.75,.85])difference(){
  intersection(){
   hull(){slab(s<0?-case_w/2-4:case_w/2,t*66-4,9,4,8,6);slab(s<0?-47:39,t*97-5,-3,8,10,6);}
   translate([0,0,-3])cylinder(r=108.3,h=18);
  }
  along_x(s<0?-case_w/2-5:case_w/2-1,t*66,12,3.6,6);
  translate([s*104.5*cos(65),t*104.5*sin(65),-4])cylinder(d=3.6,h=8);
 }
}
module cradle(){
 color([.55,.65,.8])difference(){
  slab(-battery_bay[0]/2,battery_c[1]-battery_bay[1]/2,2.6,battery_bay[0],battery_bay[1],11.4);
  along_y(0,battery_c[1]-battery_l/2-1,battery_c[2],19.6,battery_l+2);
  slab(-5,ntc_xy[1]-5,2,10,10,14);
  //RV2 access notches theupper cradle end, clear of thecell.
  for(q=align_xy)translate([q[0],q[1],2])cylinder(d=5,h=28); //thermal pad pressure window
 }
 // Removable padded clamp bridges at ends; fasten to frontcover, no cell contact.
 for(y=[battery_c[1]-27,battery_c[1]+27])color([.55,.65,.8])difference(){
  slab(-12,y-1,14,24,2,9.2);along_y(0,y-2,battery_c[2],19.6,4);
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
 color([.1,.1,.12])slab(jack_xy[0]+1.2,jack_xy[1]-4.1,0,14,8.2,12.5);
 color([.5,.5,.5])along_x(jack_xy[0]-5.2,jack_xy[1],7,6,4);
 color([.5,.5,.5])slab(usb_xy[0]-4,usb_xy[1]-4.47,0,7.35,8.94,3.31);
 color([.1,.1,.12])slab(power_xy[0]-1.25,power_xy[1]-3.25,0,2.5,6.5,3.5);
 color([.12,.12,.12])slab(ntc_xy[0]-1,ntc_xy[1]-.6,0,2,1.2,.9);
 color([.2,.6,.7])slab(ntc_xy[0]-2,ntc_xy[1]-2,.9,4,4,2.6);
}
module access_envelopes(){
 // Representative25mmheadphoneplug lower-left and28mmUSB lower-right.
 color([.1,.8,.3,.3])along_x(-49,jack_xy[1],7,10,25.5);
 color([.1,.8,.3,.3])slab(case_w/2,usb_xy[1]-6,-2.3,28,12,8);
 for(q=align_xy)color([.1,.8,.3,.2])translate([q[0],q[1],11])cylinder(d=4,h=30);
}
module assembly(){
 frame();windings();covers();if(show_foil)loop_shield();struts();enclosure();
 if(show_front_lid)lid();if(show_rear_hatch)hatch();
 for(a=[45,135,225,315])rotate([0,0,a])splice();
 board();cradle();panel_button();
 color([.28,.5,.28])along_y(battery_c[0],battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);
 if(show_whip)color([.9,.55,.1])along_y(12,case_h/2,18,1.5,210); //ahead of frameZ+/-9
 if(show_access)access_envelopes();
}
if(view=="frame")frame();else if(view=="frame_quadrant")quadrant();else if(view=="splice")splice();else if(view=="enclosure")enclosure();else if(view=="lid")lid();else if(view=="cradle")cradle();else if(view=="hatch")hatch();else if(view=="rear_cover")rear_cover();else assembly();
