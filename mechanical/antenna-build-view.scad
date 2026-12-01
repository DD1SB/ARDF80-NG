// Rev-A PREVIEW ONLY. All physical modules/parameters remain in the frozen
// receiver-envelope.scad. This file adds colours, annotations and inspection
// cuts, not wire specifications or printable geometry.
build_view=false;
show_windings=true;
show_w1=true;
show_wrx=true;
show_wvr=true;
show_shield=false;
show_winding_labels=true;
show_winding_direction=true;
show_section_view=false;
show_build_frame=true;
show_build_cover=true;
show_build_leads=true;
show_build_body=false;
build_cutaway=true;
build_frame_alpha=0.18;
build_cover_alpha=0.10;
build_shield_alpha=0.35;
build_detail="ring"; // ring / exit / shield; section selected separately

function build_z(i)=(i-4.5)*groove_pitch;
function build_colour(i)=i<6?[0.84,0.22,0.06]:i==6?[0.04,0.30,0.90]:[0.56,0.14,0.73];
function build_selected(i)=i<6?show_w1:i==6?show_wrx:show_wvr;
function build_name(i)=i<6?str("W1 T",i+1):i==6?"W_RX T1":str("W_VR T",i-6);
function build_polar(r,a,z)=[r*cos(a),r*sin(a),z];
function build_lead_selected(i)=i<2?show_w1:i<4?show_wrx:i<6?show_wvr:show_shield;
// Exactly the same circle and comb subtraction as frozen windings().
module build_turn(i){
 difference(){
  translate([0,0,build_z(i)])rotate_extrude()translate([loop_r,0])circle(d=.6,$fn=12);
  rotate([0,0,exit_angle])slab(103,-1.2,-9,14,2.4,18);
 }
}
module build_wires(){
 if(show_windings)for(i=[0:9])if(build_selected(i))color(build_colour(i))build_turn(i);
}
// Inspection cut at the right-hand sector, away from comb/gap/joints.
module build_inspection_cut(){
 rotate([0,0,-25])linear_extrude(height=60,center=true)
 polygon([[0,0],[160,0],[160*cos(50),160*sin(50)]]);
}
module build_frame(){
 if(show_build_frame)color([.58,.66,.74,build_frame_alpha])render(convexity=10)
 difference(){frame();if(build_cutaway)build_inspection_cut();}
}
module build_cover(){
 if(show_build_cover)color([.15,.70,.65,build_cover_alpha])render(convexity=10)
 difference(){covers();if(build_cutaway)build_inspection_cut();}
}
module build_foil(){
 if(show_shield)color([.82,.45,.20,build_shield_alpha])render(convexity=10)loop_shield();
}
module build_leads(){
 if(show_build_leads)for(i=[0:6])if(build_lead_selected(i))
 color(i==6?[.10,.55,.48]:build_colour(i<2?0:i<4?6:7))
 cable_tube(winding_lead_paths[i],winding_wire_d);
}
module build_line(a,b,d=.25){
 hull(){translate(a)sphere(d=d,$fn=8);translate(b)sphere(d=d,$fn=8);}
}
module build_label(p,s,size=3){
 translate(p)linear_extrude(height=.1)text(s,size=size,font="DejaVu Sans",halign="left");
}
module build_direction_arrow(i,a,reverse=false){
 // Clockwise arrow from +Z follows the already drawn minus-tangent start
 // to plus-tangent finish around the uncut circle. Absolute CW is an
 // illustration convention; only W1/W_VR relative circulation is frozen.
 color(build_colour(i)){
  build_line(build_polar(loop_r,a,build_z(i)),build_polar(loop_r+6,a,build_z(i)),.18);
  translate(build_polar(loop_r+6,a,build_z(i)))rotate([0,0,a+(reverse?90:-90)])
  linear_extrude(height=.3,center=true)polygon([[0,0],[-3,-1.2],[-3,1.2]]);
 }
}
module build_directions(){
 if(show_windings&&show_winding_direction)for(i=[0:9])if(build_selected(i)){
  build_direction_arrow(i,310);
  // W_RX intentionally has a two-headed arrow: no dot/polarity assigned.
  if(i==6)build_direction_arrow(i,314,true);
 }
}
module build_end_markers(){
 if(show_winding_labels&&show_build_leads)for(i=[0:6])if(build_lead_selected(i)){
  p=winding_lead_paths[i][len(winding_lead_paths[i])-1];
  color(i==6?[.10,.55,.48]:build_colour(i<2?0:i<4?6:7))
  translate(p)if(i==0||i==4)sphere(d=1.3,$fn=16);else cube([.9,.9,.9],center=true);
 }
}
module build_ring_labels(){
 if(show_winding_labels){
  for(i=[0:9])if(show_windings&&build_selected(i))color(build_colour(i)){
   p=build_polar(loop_r,0,build_z(i));q=[122,-28+6*i,12];
   build_line(p,q);build_label(q,str("G",i+1," [",i,"] ",build_name(i)),2.5);
  }
  color([.08,.12,.16]){
   build_label([-86,134,12],"90 deg: 6 mm shield gap",3);
   build_label([-86,126,12],"DO NOT BRIDGE SHIELD GAP",3);
   build_line(build_polar(foil_r,gap_angle,0),[-8,124,12]);
   build_label([-118,78,12],"110 deg: comb / lead exit",3);
   build_line(build_polar(loop_r,exit_angle,0),[-74,79,12]);
   if(show_windings){
    build_label([-88,-139,12],"W1 + W_VR: same circulation from +Z",3);
    build_label([-88,-146,12],"CW shown only as a drawing convention; W_RX has no polarity",2.3);
   }
  }
 }
}
module build_j4_markers(){
 // Pad-to-lead anchors from frozen native-derived paths, not a relocated J4.
 for(i=[0:6])if(build_lead_selected(i)){
  p=winding_lead_paths[i][0];
  color(i==6?[.10,.55,.48]:build_colour(i<2?0:i<4?6:7))
  translate(p)cube([.9,.9,.9],center=true);
 }
 if(show_winding_labels)for(i=[0:6])if(build_lead_selected(i)){
  p=winding_lead_paths[i][len(winding_lead_paths[i])-1];q=[5,118-3*i,28];
  names=["W1 dot -> J4.1","W1 end -> J4.2","W_RX end1 -> J4.3","W_RX end2 -> J4.4","W_VR dot -> J4.5","W_VR end -> J4.6","SHIELD -> J4.7 ONLY"];
  color(i==6?[.10,.55,.48]:build_colour(i<2?0:i<4?6:7)){
   build_line(p,q,.12);build_label(q,names[i],1.3);
  }
 }
 if(show_winding_labels)color([.08,.12,.16]){
  build_label([2,78,14],"J4",2);
  build_label([-29,86,14],"cover port",1.5);
  build_label([-50,110,14],"110 deg comb",1.5);
 }
}
module build_exit_view(){
 // Crop ONLY inspection frame/cover, never the physical frame() module.
 intersection(){union(){build_frame();build_cover();build_foil();}
 translate([-57,65,-12])cube([63,53,35]);}
 intersection(){build_wires();translate([-57,96,-8])cube([35,20,16]);}
 build_leads();build_end_markers();build_j4_markers();
 // Ghosted upper service-cover region: same physical modules, cropped only
 // for inspection so the native port and the J4-side fan-out stay visible.
 if(show_build_body)%intersection(){
  roll_body(){enclosure();lid();}
  translate([-24,65,-16])cube([45,22,48]);
 }
}
module build_section_slice(){
 // True orthographic radial/axial section at 15 deg, between the native
 // 0/30 deg ribs, away from joints, attachment ears, comb and shield gap.
 intersection(){
  translate([-100,0])projection(cut=true)rotate([-90,0,0])rotate([0,0,-15])children();
  translate([-1,-10])square([17,20]);
 }
}
module build_section_line(a,b,w=.035){
 hull(){translate(a)circle(d=w,$fn=8);translate(b)circle(d=w,$fn=8);}
}
module build_section_text(p,s,size=.85){
 translate(p)text(s,size=size,font="DejaVu Sans",halign="left",valign="center");
}
module build_section_view(){
 // Thin coloured preview layers of a true 2D section; export guard below.
 if(show_build_frame)color([.64,.69,.74])linear_extrude(height=.1)build_section_slice()frame();
 if(show_build_cover)color([.15,.70,.65])linear_extrude(height=.1)build_section_slice()covers();
 if(show_shield)color([.82,.45,.20])linear_extrude(height=.1)build_section_slice()loop_shield();
 if(show_windings)for(i=[0:9])if(build_selected(i))color(build_colour(i))linear_extrude(height=.1)build_section_slice()build_turn(i);
 if(show_winding_labels){
  for(i=[0:9])color(build_colour(i))linear_extrude(height=.15){
   z=build_z(i);build_section_line([10.2,z],[14.5,z]);
   build_section_text([15,z],str("G",i+1," [",i,"]  ",build_name(i)),.72);
  }
  color([.08,.12,.16])linear_extrude(height=.15){
   build_section_text([0,12],"Radial section at 15 deg; dimensions in mm",1);
   build_section_text([0,10.5],"+Z / G10 above; -Z / G1 below",.85);
   build_section_text([0,-11],"OUTWARD-FACING grooves; wire centre R109.8",.85);
   build_section_text([0,-12.5],"Groove profile 0.8; wire model 0.6; pitch 1.2",.85);
   build_section_text([0,-14],"Sleeve R110.4-111.2; foil R111.2, 0.05 thick",.85);
   build_section_text([0,-15.5],"Sleeve/foil 14 wide; frame 18 deep; mean loop D219.6",.85);
   build_section_text([26,8.5],"Printed retaining lip",.75);
   build_section_line([14,8.2],[25.5,8.5]);
   build_section_text([26,7],"Insulating sleeve",.75);
   build_section_line([10.8,6.7],[25.5,7]);
   build_section_text([26,6],"Copper foil (outside sleeve)",.75);
   build_section_line([11.25,6.3],[25.5,6]);
   build_section_text([26,-8],"Printed frame / relieved inside",.75);
   build_section_line([8.5,-6],[25.5,-8]);
   build_section_line([1,-9],[1,9]);
   for(z=[-9,9])build_section_line([.5,z],[3.5,z]);
   build_section_text([-1,0],"18",.85);
   build_section_line([2,-5.4],[2,-4.2]);
   for(z=[-5.4,-4.2])build_section_line([1.7,z],[3,z]);
   build_section_text([-.5,-4.8],"1.2",.7);
  }
 }
}
module antenna_build_view(){
 // PNG/GUI preview sets $preview=true. Ordinary STL/DXF/CGAL exports are
 // rejected here; physical part views above bypass this entire module.
 assert($preview,"BUILD GUIDE IS PREVIEW ONLY. Export view=frame/frame_quadrant/splice with build_view=false.");
 if(show_section_view)build_section_view();
 else if(build_detail=="exit")build_exit_view();
 else{
  build_frame();build_cover();build_foil();build_wires();
  build_leads();build_end_markers();build_directions();
  build_ring_labels();
 }
}
