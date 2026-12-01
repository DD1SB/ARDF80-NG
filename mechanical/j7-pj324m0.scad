// XKB X-PJ-324M0 A1; conservative nut/tool envelopes, not cosmetic CAD.
jack_body_size=[14.2,11.5,6.45];
jack_axis_z=3;
jack_thread_length=3.55;
jack_hole_d=6.6;
jack_panel_t=1.2;
jack_nut_d=10; //maximum permitted nut OD; incoming hardware must be checked
jack_nut_t=2;  //maximum permitted thickness; no additional washer assumed
jack_foil_margin=3;
jack_panel_outer_x=jack_xy[0]-jack_panel_t;

module jack_body_clearance(extra=.3){
 slab(jack_xy[0]-.01,jack_xy[1]-jack_body_size[1]/2-extra,-extra,
      jack_body_size[0]+extra+.01,jack_body_size[1]+2*extra,jack_body_size[2]+2*extra);
}
module jack_panel_support(){
 // A local inward seat supports the body shoulder; the outer shell is unchanged.
 along_x(jack_panel_outer_x,jack_xy[1],jack_axis_z,16,jack_panel_t);
}
module jack_panel_cuts(){
 // Recess the existing 2.5mm wall, leaving 1.2mm for the short M6 thread.
 along_x(-case_w/2-1,jack_xy[1],jack_axis_z,14,
         jack_panel_outer_x+case_w/2+1);
 along_x(-case_w/2-4,jack_xy[1],jack_axis_z,jack_hole_d,12);
 jack_body_clearance();
}
module jack_foil_keepout(){
 // No grounded foil inside this volume: TP4 remains the sole enclosure bond.
 slab(jack_xy[0]-jack_thread_length-jack_foil_margin,
      jack_xy[1]-jack_body_size[1]/2-jack_foil_margin,-jack_foil_margin,
      jack_body_size[0]+jack_thread_length+2*jack_foil_margin,
      jack_body_size[1]+2*jack_foil_margin,jack_body_size[2]+2*jack_foil_margin);
 along_x(jack_xy[0]-jack_thread_length-jack_foil_margin,jack_xy[1],jack_axis_z,
         jack_nut_d+2*jack_foil_margin,jack_thread_length+2*jack_foil_margin);
}
module jack_foil_patch(){
 // Only the local shield stencil is shown; it continues into enclosure foil.
 color([.82,.45,.2,.55])difference(){
  slab(-case_w/2+wall+.05,jack_xy[1]-8,-4,.05,22,17);
  jack_foil_keepout();
 }
}
module headphone_jack(){
 color([.1,.1,.12])slab(jack_xy[0],jack_xy[1]-5.75,0,14.2,11.5,6.45);
 color([.7,.7,.72])difference(){
  along_x(jack_xy[0]-jack_thread_length,jack_xy[1],jack_axis_z,6,jack_thread_length);
  along_x(jack_xy[0]-jack_thread_length-.1,jack_xy[1],jack_axis_z,3.6,jack_thread_length+.2);
 }
 color([.7,.7,.72])difference(){
  along_x(jack_panel_outer_x-jack_nut_t,jack_xy[1],jack_axis_z,jack_nut_d,jack_nut_t);
  along_x(jack_panel_outer_x-jack_nut_t-.1,jack_xy[1],jack_axis_z,6,jack_nut_t+.2);
 }
}
module jack_service_access(){
 // Remove nut first, then covers/PCB screws; no loop/control removal needed.
 color([.2,.6,1,.2])along_x(jack_panel_outer_x-15,jack_xy[1],jack_axis_z,14,15);
}
