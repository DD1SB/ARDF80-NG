// Direct upper-enclosure entry: physical plastic parts and explicit fit proxies.
// Assembly axes throughout this file. Receiver PCB and body roll stay unchanged.
module unroll_body(){
 translate([0,0,body_axis_z])rotate([0,-body_roll_deg,0])
 translate([0,0,-body_axis_z])children();
}
module entry_case_opening(){
 // Open all the way to the component-side lid: no jacket threading, no roof
 // added to the enclosure print. Lid removal opens the slot for body service.
 unroll_body()slab(-17.5,80.5,7,28.5,6,8.3);
}
module entry_mount_nut_pockets(){
 // Ordinary full M3 nuts captured1mm into the inner body walls;1.5mm
 // wall remains behind each nut. Fit before PCB; external screw service.
 // Extend only the hex roof to45deg in the enclosure's native print axes.
 unroll_body()for(s=[-1,1],t=[-1,1])
 translate([-2.5,t*66,s<0?-12.5:30.4])linear_extrude(height=1.1)union(){
  circle(d=5.8/cos(30),$fn=6);
  polygon([[-4.7,0],[-1.3,3.4],[-1.3,-3.4]]);
 }
}
module cassette_cover_holes(){
 unroll_body()for(q=fdm_cover_fasteners)
  union(){
   along_x(-18,q[0],q[1],3.4,10);
   // Standard M3 DIN7991 head, flush at the existing outer cover face.
   translate([-16.5,q[0],q[1]])rotate([0,90,0])
   cylinder(d1=6.4,d2=3.4,h=1.7);
  }
 // Reversed saddle fastener: full nut bears on the cartridge's -X face.
 // Through hex recess in the existing lid thickness; no new mating datum.
 unroll_body()translate([-17.5,fdm_cassette_fastener_y,fdm_saddle_fastener_z])
 rotate([0,90,0])cylinder(d=5.8/cos(30),h=3.6,$fn=6);
}
module entry_footprints(d=fdm_entry_width){
 for(p=fdm_entry_paths)for(i=[0:len(p)-2])hull(){
  translate([p[i][0],p[i][1]])circle(d=d,$fn=24);
  translate([p[i+1][0],p[i+1][1]])circle(d=d,$fn=24);
 }
}
module entry_carrier_cuts(){
 translate([0,0,fdm_entry_floor])linear_extrude(height=fdm_cover_top-fdm_entry_floor+1)
 intersection(){entry_footprints();circle(r=fdm_cable_r+fdm_channel_w/2,$fn=360);}
}
module entry_lip_cuts(){
 translate([0,0,fdm_carrier_top-fdm_lip_d-.01])linear_extrude(height=fdm_lip_d+.01)
 entry_footprints();
}
module splice_cassette(){
 // Print 1.6mm BACK PLATE FLAT DOWN (world -X face). Partition grows from plate;
 // there is no circumferential roof and no unsupported arm in print axes.
 color([.26,.66,.69])difference(){union(){
  translate(fdm_cassette_origin)cube(fdm_cassette_size);
  // Upper screw/nut sits above the partition, away from the E-feed corridor.
  // A blind bore into the partition would leave an unsupported printed ledge.
  slab(-14,60,13.8,1.6,6,9.7);
  // Local lower bolt land; clear of the unchanged PCB reserve/rails.
  slab(-14,74.9,-4.8,1.6,6.5,7.8);
  translate(fdm_partition_origin)cube(fdm_partition_size);
  // 1mm locating rails, 0.2mm clearance to the reserved 14 x11 PCB.
  for(y=[60.5,72.9])slab(-12.4,y,-2.7,2,1,16.4);
  for(z=[-2.7,12.7])slab(-12.4,61.5,z,2,12.4,1);
 }
 for(q=fdm_cover_fasteners){
  along_x(-14,q[0],q[1],3.4,5);
  // 0.6mm axial recess permits ordinary M3x6 with full nut engagement.
  // Flat backplate remains1.0mm; vertical print-axis pocket has no roof.
  translate([-13,q[0],q[1]])rotate([0,90,0])cylinder(d=5.8/cos(30),h=.7,$fn=6);
 }
 // Clear the existing lower PCB cover post without moving its datum.
 along_x(-14.1,76,-6.5,7.2,2.2);
 // Head-profile clearance trims only the front of the outer PCB rail;
 // its locating face stays fixed and at least0.8mm rail remains.
 clamp_screw_cut(fdm_saddle_fastener_z,3.4,-11.3,1.7,6.4/3.4);
 along_x(-14,fdm_cassette_fastener_y,fdm_saddle_fastener_z,3.4,5);
 // 0.2mm clearance for the saddle's 0.6mm locating overlap; 0.8mm back remains.
 slab(-13.2,76.8,2.8,.8,4.8,7.4);
 // Flat backplate bears the ordinary full nut; head is now in the saddle.
 }
}
module clamp_screw_cut(z,d=3.4,x=-14,l=8,scale_end=1){
 // Teardrop M3 clearance: circular lower part, 45deg roof.
 // Horizontal screw hole needs ZERO support in the saddle's flat-Z print.
 translate([x,fdm_cassette_fastener_y,z])rotate([0,90,0])
 linear_extrude(height=l,scale=scale_end)polygon(concat(
  [for(a=[135:15:405])[-d/2*sin(a),d/2*cos(a)]],[[-d/2*sqrt(2),0]]));
}
module saddle_channel(p){
 for(i=[0:len(p)-2])hull()for(j=[i,i+1])
  let(t=p[j==0?1:j]-p[j==0?0:j-1],a=atan2(-t[0],t[1]))
  translate([p[j][0],p[j][1],0])rotate([0,0,a])rotate([90,0,0])linear_extrude(height=.02,center=true)
  polygon([[-3.4,fdm_saddle_apex_z+3.4],[0,fdm_saddle_apex_z],[3.4,fdm_saddle_apex_z+3.4],[3.4,22],[-3.4,22]]);
}
module entry_saddle(){
 // Separate twin cradle, print Z3 bottom DOWN. Common nonconductive strap
 // passes through the two vertical slots and around BOTH intact jackets.
 // Both ends must pass the independent axial pull test without PVC crushing.
 color([.24,.65,.45])difference(){union(){
  slab(-13,77,3,21.6,4.4,7);
  slab(-12.4,73,3,2.8,8.4,7);
 }
 for(p=fdm_saddle_paths)saddle_channel(p);
 for(x=[-11.6,7.2])slab(x-.6,78,2,1.2,2.7,13);
 // Local step around the unchanged cassette PCB locating rail.
 slab(-12.5,72.9,2.9,2.1,1.1,7.2);
 clamp_screw_cut(fdm_saddle_fastener_z);
 // Reversed standard M3 DIN7991 head, flush at X-9.6. The locally
 // thickened arm leaves 1.1mm bearing web behind the 1.7mm countersink.
 clamp_screw_cut(fdm_saddle_fastener_z,3.4,-11.3,1.7,6.4/3.4);
 // Open 45deg tool channel for a normal 2mm L-key. At the right strap
 // slot the 1mm-thick front web retains >1.8mm height above this channel.
 clamp_screw_cut(fdm_saddle_fastener_z,5.4,-9.6,19.6);
 // Local front-edge relief gives the ENTIRE saddle >=1mm to J4 service.
 // Both strap slots and their webs stay outside this small relief.
 slab(-9.5,76.9,2.9,15.1,0.9,20);
 }
}
module splice_PCB_reserve(){
 // Envelope ONLY. No invented layout/holes/core colours; not a print part.
 color([.13,.40,.20,.65])translate(fdm_splice_PCB_origin)cube(fdm_splice_PCB_size);
 color([.7,.3,.1,.15])translate(fdm_splice_PCB_origin+[fdm_splice_PCB_size[0],0,0])
 cube([1.2,fdm_splice_PCB_size[1],fdm_splice_PCB_size[2]]);
}
module shield_return(){color([.1,.55,.48])cable_tube(fdm_shield_return_path,winding_wire_d,[0,1,0]);}
module entry_parts(){splice_cassette();entry_saddle();}
module print_splice_cassette(){
 rotate([0,-90,0])translate([14,-60.5,2.7])splice_cassette();
}
module print_entry_saddle(){translate([13,-74,-3])entry_saddle();}
