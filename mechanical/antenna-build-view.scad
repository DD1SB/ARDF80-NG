// BUILD GUIDE ONLY; physical exports take priority and never contain overlays.
build_view=false;
build_cached_frame=false;
show_windings=true;
// Logical groups filter output leads; all groups share ONE jacket path.
show_w1=true; show_wrx=true; show_wvr=true;
show_build_shield_lead=true;
show_shield=false;
show_winding_labels=true;
show_winding_direction=true;
show_section_view=false;
show_build_frame=true;
show_build_cover=true;
show_build_leads=true;
show_build_body=false;
build_cutaway=false;
build_frame_alpha=.18;
build_cover_alpha=.10;
build_shield_alpha=.35;
build_detail="ring";
module build_line(a,b,d=.3){hull(){translate(a)sphere(d=d,$fn=8);translate(b)sphere(d=d,$fn=8);}}
module build_label(p,s,size=3){translate(p)linear_extrude(height=.1)text(s,size=size,font="DejaVu Sans",halign="left");}
module build_inspection_cut(){rotate(-25)linear_extrude(height=60,center=true)polygon([[0,0],[160,0],[160*cos(50),160*sin(50)]]);}
module build_physical_frame(){if(build_cached_frame)translate([0,0,fdm_bottom])import("../build/antenna-reva-print/frame.stl");else frame();}
module build_frame(){if(show_build_frame)color([.58,.66,.74,build_frame_alpha])render(convexity=10)difference(){build_physical_frame();if(build_cutaway)build_inspection_cut();}}
module build_cover(){if(show_build_cover)color([.15,.70,.65,build_cover_alpha])render(convexity=10)difference(){covers();if(build_cutaway)build_inspection_cut();}}
module build_foil(){if(show_shield)color([.82,.45,.20,build_shield_alpha])render(convexity=10)loop_shield();}
module build_wires(){if(show_windings)color([.88,.65,.22])cable_tube(fdm_cable_path,fdm_cable_d);}
function build_group_selected(i)=i<2?show_w1:i<4?show_wrx:i<6?show_wvr:show_build_shield_lead;
module build_leads(){if(show_build_leads)for(i=[0:6])if(build_group_selected(i))color(winding_lead_colors[i])cable_tube(winding_lead_paths[i],winding_wire_d);}
module build_ring_labels(){if(show_winding_labels)color([.08,.12,.16]){
 build_label([-88,132,22],"LiYY 10 x 0.14 mm2 — UNSHIELDED",3);
 build_label([-90,-136,22],"One pass: W1=6 cores; RX=1; VR=3",3);
 build_label([-90,-144,22],"7 series links; core colours not yet assigned",2.6);
 build_label([-80,123,22],"90 deg: 6 mm gap — DO NOT BRIDGE",2.5);
 build_line([0,114,20],[-4,120,22]);
 build_label([-90,76,26],"BOTH jackets -> upper MAIN enclosure",2.5);
}}
module build_directions(){if(show_windings&&show_winding_direction)color([.65,.36,.07]){
 translate([fdm_cable_r*cos(310),fdm_cable_r*sin(310),fdm_cable_z+4])rotate(220)
 linear_extrude(height=.4)polygon([[0,0],[-5,-1.5],[-5,1.5]]);
}}
module build_exit_view(){
 intersection(){union(){build_frame();build_cover();build_foil();build_wires();}
  translate([-58,60,-4])cube([116,55,30]);}
 build_leads();if(show_build_shield_lead)shield_return();
 if(show_build_body)color([.58,.65,.73,.16])render()intersection(){
  roll_body()enclosure();translate([-22,59,-5])cube([44,27,37]);}
 entry_parts();splice_PCB_reserve();
 if(show_winding_labels){
  color([.08,.12,.16]){
   build_label([-27,118,26],"Paired R30 bends; NO external joints / splice box",1.7);
   build_label([-27,113,26],"14 x11 splice PCB + 7 links INSIDE enclosure",1.7);
  }
  for(i=[0,len(fdm_cable_path)-1])let(p=fdm_cable_path[i],q=[i==0?19:-25,65,25])color([.6,.32,.05]){
   translate(p)sphere(d=1.2);build_line(p,q,.2);build_label(q,i==0?"A: strip INSIDE":"B: strip INSIDE",1.5);
  }
 }
}
module build_internal_view(){
 intersection(){build_wires();translate([-16,60,-4])cube([32,25,33]);}
 // Cut away the near case wall and lower receiver PCB for service inspection.
 // Physical exports retain both; only this preview omits the obscuring faces.
 color([.58,.65,.73,.25])render()intersection(){roll_body()enclosure();translate([-22,59,-5])cube([8,27,37]);}
 color([.3,.3,.32,.35])render()intersection(){roll_body()board();translate([-18,59,16])cube([36,26,16]);}
 roll_body()for(e=component_envelopes)if(e[0]=="J4"||e[0]=="J9")
  color([.3,.3,.32,.7])translate(e[1])cube(e[2]);
 entry_parts();splice_PCB_reserve();build_leads();shield_return();
}
module build_service_view(){
 frame();covers();build_wires();entry_parts();splice_PCB_reserve();
 translate([30,0,0])roll_body()electronics_assembly();
 translate([-25,0,0])roll_body()lid();
 // Four forks intentionally removed; cable bends/cartridge remain stationary.
}

module build_section_slice(){intersection(){translate([-100,0])projection(cut=true)rotate([-90,0,0])rotate(-15)children();translate([0,0])square([16,24]);}}
module build_section_view(){
 if(show_build_frame)color([.64,.69,.74])linear_extrude(height=.1)build_section_slice()build_physical_frame();
 if(show_build_cover)color([.15,.70,.65])linear_extrude(height=.12)build_section_slice()covers();
 if(show_shield)color([.82,.45,.20])linear_extrude(height=.14)build_section_slice()loop_shield();
 if(show_windings)color([.88,.65,.22])translate([fdm_cable_r-100,fdm_cable_z,0])cylinder(d=fdm_cable_d,h=.16);
 if(show_winding_labels)color([.08,.12,.16]){
  build_label([-2,26,0],"NARROW / DEEP LiYY CARRIER",1);
  build_label([-2,24,0],"10 radial x 17 Z; D219.6 cable centreline",.8);
  build_label([-2,1,0],"6.8 opening / 3.4 V depth / 45 deg cradle",.7);
  build_label([-2,-.5,0],"0.8 outer wall; 2.4 inner; 1.6 floor",.7);
  build_label([-2,-2,0],"2.0 lid; 1.2 x 2.0 lips; 0.2 bond gap",.7);
  build_label([-2,-3.5,0],"Both parts flat / ZERO SUPPORT",.8);
 }
}
module antenna_build_view(){
 assert($preview,"BUILD GUIDE IS PREVIEW ONLY. Export physical frame/antenna_cover views instead.");
 if(show_section_view)build_section_view();else if(build_detail=="exit")build_exit_view();else if(build_detail=="internal")build_internal_view();else if(build_detail=="service")build_service_view();
 else{build_frame();build_cover();build_foil();build_wires();build_leads();build_ring_labels();build_directions();}
}
