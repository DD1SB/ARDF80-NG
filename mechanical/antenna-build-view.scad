// Rev-A support-free frame BUILD PREVIEW ONLY. Physical geometry is defined
// in receiver-envelope.scad and generated antenna-fdm-parameters.scad.
build_view=false;
build_cached_frame=false; // renderer may reuse the audited print STL; GUI defaults to native geometry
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
show_build_shield_lead=false; // show sole return without overlaying the foil
show_build_body=false;
build_cutaway=true;
build_frame_alpha=0.18;
build_cover_alpha=0.10;
build_shield_alpha=0.35;
build_detail="ring"; // ring / exit / shield; section selected separately

function build_z(i)=fdm_top-fdm_groove_d+fdm_wire_d/2;
function build_colour(i)=i<6?[0.84,0.22,0.06]:i==6?[0.04,0.30,0.90]:[0.56,0.14,0.73];
function build_selected(i)=i<6?show_w1:i==6?show_wrx:show_wvr;
function build_name(i)=i<6?str("W1 T",i+1):i==6?"W_RX T1":str("W_VR T",i-6);
function build_polar(r,a,z)=[r*cos(a),r*sin(a),z];
function build_lead_selected(i)=i<2?show_w1:i<4?show_wrx:i<6?show_wvr:(show_shield||show_build_shield_lead);
// Uses the actual generated groove centreline and tray endpoints.
module build_turn(i){cable_tube(fdm_turn_paths[i],fdm_wire_d);}
module build_wires(){
 if(show_windings){
  for(i=[0:9])if(build_selected(i))color(build_colour(i))build_turn(i);
  for(i=[0:6])if(build_selected(i<5?0:7))color(build_colour(i<5?0:7))cable_tube(fdm_crossovers[i],fdm_wire_d);
 }
}
// Inspection cut at the right-hand sector, away from comb/gap/joints.
module build_inspection_cut(){
 rotate([0,0,-25])linear_extrude(height=60,center=true)
 polygon([[0,0],[160,0],[160*cos(50),160*sin(50)]]);
}
module build_physical_frame(){
 if(build_cached_frame)translate([0,0,fdm_bottom])import("../build/antenna-reva-print/frame.stl");else frame();
}
module build_frame(){
 if(show_build_frame)color([.58,.66,.74,build_frame_alpha])render(convexity=10)
 difference(){build_physical_frame();if(build_cutaway)build_inspection_cut();}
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
  build_line(build_polar(fdm_radii[i],a,build_z(i)),build_polar(fdm_radii[i],a,build_z(i)+1),.18);
  translate(build_polar(fdm_radii[i],a,build_z(i)+1))rotate([0,0,a+(reverse?90:-90)])
  linear_extrude(height=.3,center=true)polygon([[0,0],[-1.5,-.35],[-1.5,.35]]);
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
   p=build_polar(fdm_radii[i],0,build_z(i));q=[122,-28+6*i,12];
   build_line(p,q);build_label(q,str("G",i+1," [",i,"] ",build_name(i)),2.5);
  }
  color([.08,.12,.16]){
   build_label([-86,134,12],"90 deg: 6 mm shield gap",3);
   build_label([-86,126,12],"DO NOT BRIDGE SHIELD GAP",3);
   build_line(build_polar(fdm_od_r,gap_angle,fdm_top),[-8,124,12]);
   build_label([-118,78,12],"110 deg: comb / lead exit",3);
   build_line(build_polar(fdm_id_r,exit_angle,fdm_top),[-74,79,12]);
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
 intersection(){build_wires();translate([-57,86,2])cube([35,30,8]);}
 build_leads();build_end_markers();build_j4_markers();
 // Ghosted upper service-cover region: same physical modules, cropped only
 // for inspection so the native port and the J4-side fan-out stay visible.
 if(show_build_body)%intersection(){
  roll_body(){enclosure();lid();}
  translate([-24,65,-16])cube([45,22,48]);
 }
}
module build_section_slice(){
 // True radial section at 15 degrees, away from holes, joints and lead tray.
 intersection(){
  translate([-90,0])projection(cut=true)rotate([-90,0,0])rotate([0,0,-15])children();
  translate([0,0])square([26,10]);
 }
}
module build_section_line(a,b,w=.04){
 hull(){translate(a)circle(d=w,$fn=8);translate(b)circle(d=w,$fn=8);}
}
module build_section_text(p,s,size=.8){
 translate(p)text(s,size=size,font="DejaVu Sans",halign="left",valign="center");
}
module build_section_view(){
 if(show_build_frame)color([.64,.69,.74])linear_extrude(height=.1)build_section_slice()build_physical_frame();
 if(show_build_cover)color([.15,.70,.65])linear_extrude(height=.1)build_section_slice()covers();
 if(show_shield)color([.82,.45,.20])linear_extrude(height=.1)build_section_slice()loop_shield();
 if(show_windings)for(i=[0:9])if(build_selected(i))color(build_colour(i))linear_extrude(height=.15){
  translate([fdm_radii[i]-90,build_z(i)])circle(d=fdm_wire_d,$fn=24);
  build_section_line([fdm_radii[i]-90,6],[fdm_radii[i]-90,9]);
  translate([fdm_radii[i]-90,9.5])rotate(75)text(str("G",i+1," [",i,"]"),size=.65,font="DejaVu Sans");
 }
 if(show_winding_labels){
  color([.08,.12,.16])linear_extrude(height=.15){
   build_section_text([3,17],"NEW: top-open radial grooves / flat bed face",1);
   build_section_text([3,15.5],"15 deg normal section; dimensions in mm",.85);
   build_section_text([3,1],"Bed-contact face; 3.2 body; 2.6 groove-floor thickness",.8);
   build_section_text([3,-.5],"0.6 wide x 0.6 deep U; 1.4 pitch; 0.8 webs/outer land",.8);
   build_section_text([3,-2],"Separate flat 0.8 insulating cover; foil on top/outside/bottom",.8);
   build_section_text([3,-3.5],"Cover is installed AFTER winding; no printed channel roof",.8);
   build_section_line([4.9,2.3],[24,2.3]);
   build_section_text([12,2],"19.1",.8);
  }
  for(i=[0:9])color(build_colour(i))linear_extrude(height=.15)
   build_section_text([3+(i<5?0:15),-5-1.1*(i%5)],str("G",i+1," [",i,"] ",build_name(i)),.75);
 }
}
module antenna_build_view(){
 // PNG/GUI preview sets $preview=true. Ordinary STL/DXF/CGAL exports are
 // rejected here; physical part views above bypass this entire module.
 assert($preview,"BUILD GUIDE IS PREVIEW ONLY. Export view=frame/frame_quadrant/splice/antenna_cover with build_view=false.");
 if(show_section_view)build_section_view();
 else if(build_detail=="exit")build_exit_view();
 else{
  build_frame();build_cover();build_foil();build_wires();
  build_leads();build_end_markers();build_directions();
  build_ring_labels();
 }
}
