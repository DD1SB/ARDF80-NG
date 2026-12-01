# Final ground-domain and loop-shield audits

**CONFIRMED BY DESIGN/DRC — PASS:** `verify-m7c.py` independently compares all447 numbered electrical pads/103 nets with schematic XML and native connected copper, checks protection pins, USB shell, TP4, NPTH holes and the single loop-shield terminal. Full DRC reports no inter-net bridge or unconnected item. The final plane contains protected ground only.

- Raw cell negative: **J2.2, Q1.1, U2.6, C4.2**, and no other component pad. Q1.3 is protected receiver ground; Q1.2/5 common drain, Q1.4 charge gate from U2.3, Q1.6 discharge gate from U2.1.
- USB ground contacts/shell, charger EP, TP4 and receiver ground are **BATT_PROT_N**. Ground stitches are on this net only. RT1 return is protected ground; C4 alone bypasses U2 to raw negative.
- H1–H4 are isolated NPTH with copper keepouts; no grounded screw/standoff function is assumed. Insulating forks and short nonconductive hardware remain the construction requirement.
- **J4.7** is the one external gapped-loop-shield return; J4.8 is NC. W1=1/2, W_RX=3/4, W_VR=5*/6; winding terminals must not be confused with shield terminals.
- TP4 connects removable enclosure foil using one short secured insulated lead/contact. Keep the foil clear of the cell can, raw-negative tab/cable, battery connector contacts, NPTH fasteners and jack sleeve. The foil may be continuous inside the grip; it must not connect across the loop's gap or create a second return at a frame fork.

**TO BE VERIFIED ON REV-A HARDWARE:** disconnected-cell continuity inspection of assembled insulation/shields, proper pack polarity and MOSFET behavior. MOSFET/body-diode conduction means an assembled board does not necessarily read infinite resistance raw-to-protected; distinguish intended device paths from direct copper/fixture shorts. Earth-referenced USB and oscilloscope connections can bypass protection if a second clip is attached to raw negative. Use floating cell emulation and protected-ground probe references during bring-up. No second protection PCB is assumed in the two-wire cell assembly.
