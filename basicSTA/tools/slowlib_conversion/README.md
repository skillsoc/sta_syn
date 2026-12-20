# Nangate/FreePDK45 → GPDK045 slow.lib conversion tools

| Script | Purpose |
|---|---|
| `libinfo.py lib json` | dump cells/pins/functions of a liberty file |
| `mkmap.py` | build `cellmap.json`: truth-table match of every used Nangate cell against slow.lib, closest drive, pin map |
| `conv_netlist.py in.v[.gz] out.v[.gz]` | rename cells and pins, drop fill/tap cells; instance/net names unchanged |
| `conv_spef.py in.spef.gz out.spef.gz` | remap `inst:PIN` and `*D` cell names (R/C untouched) |
| `conv_sdc.py netlist top in.sdc out.sdc` | remap leaf-pin and lib-cell references in an SDC |
| `retime_sdc.py in.sdc out.sdc period` | change the clock period and scale I/O delays with it |
| `mkvt.py slow.lib out.lib HVT|LVT seed` | create the Vt variants (HVT seed 4501, LVT seed 4502) |
| `vt_netlist.py slow.lib in.v out.v HVT|LVT` | rename every cell in a netlist to its _HVT/_LVT flavour |
| `vt_leakage.py netlist lib...` | total cell leakage of a netlist |
| `libarcs.py`, `flatten.py`, `minista.py` | simplified STA used to pick clock periods (estimates only) |

Requires Python 3 and `pip install liberty-parser` (for libinfo/libarcs).
Run them as `python3 script.py …`; they import `vparse.py` and `boolexpr.py` from the same folder.

## Cell map (`cellmap.json`)
| Nangate cell | slow.lib cell | Pin renames |
|---|---|---|
| AND2_X1 | AND2X1 | A1→A, A2→B, ZN→Y |
| AND2_X2 | AND2X2 | A1→A, A2→B, ZN→Y |
| AND2_X4 | AND2X4 | A1→A, A2→B, ZN→Y |
| AND3_X1 | AND3X1 | A1→A, A2→B, A3→C, ZN→Y |
| AND3_X2 | AND3X2 | A1→A, A2→B, A3→C, ZN→Y |
| AND3_X4 | AND3X4 | A1→A, A2→B, A3→C, ZN→Y |
| AND4_X1 | AND4X1 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| AND4_X2 | AND4X2 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| AND4_X4 | AND4X4 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| AOI211_X1 | AOI211X1 | A→B0, B→C0, C1→A0, C2→A1, ZN→Y |
| AOI211_X2 | AOI211X2 | A→B0, B→C0, C1→A0, C2→A1, ZN→Y |
| AOI211_X4 | AOI211X4 | A→B0, B→C0, C1→A0, C2→A1, ZN→Y |
| AOI21_X1 | AOI21X1 | A→B0, B1→A0, B2→A1, ZN→Y |
| AOI21_X2 | AOI21X2 | A→B0, B1→A0, B2→A1, ZN→Y |
| AOI21_X4 | AOI21X4 | A→B0, B1→A0, B2→A1, ZN→Y |
| AOI221_X1 | AOI221X1 | A→C0, B1→A0, B2→A1, C1→B0, C2→B1, ZN→Y |
| AOI221_X2 | AOI221X2 | A→C0, B1→A0, B2→A1, C1→B0, C2→B1, ZN→Y |
| AOI222_X1 | AOI222X1 | A1→A0, A2→A1, B1→B0, B2→B1, C1→C0, C2→C1, ZN→Y |
| AOI222_X2 | AOI222X2 | A1→A0, A2→A1, B1→B0, B2→B1, C1→C0, C2→C1, ZN→Y |
| AOI222_X4 | AOI222X4 | A1→A0, A2→A1, B1→B0, B2→B1, C1→C0, C2→C1, ZN→Y |
| AOI22_X1 | AOI22X1 | A1→A0, A2→A1, B1→B0, B2→B1, ZN→Y |
| AOI22_X2 | AOI22X2 | A1→A0, A2→A1, B1→B0, B2→B1, ZN→Y |
| AOI22_X4 | AOI22X4 | A1→A0, A2→A1, B1→B0, B2→B1, ZN→Y |
| BUF_X1 | BUFX2 | Z→Y |
| BUF_X16 | BUFX16 | Z→Y |
| BUF_X2 | BUFX2 | Z→Y |
| BUF_X32 | BUFX20 | Z→Y |
| BUF_X4 | BUFX4 | Z→Y |
| BUF_X8 | BUFX8 | Z→Y |
| CLKBUF_X1 | CLKBUFX2 | Z→Y |
| CLKBUF_X2 | CLKBUFX2 | Z→Y |
| CLKBUF_X3 | CLKBUFX3 | Z→Y |
| DFFR_X1 | DFFRX1 | same pin names |
| DFFR_X2 | DFFRX2 | same pin names |
| DFFS_X1 | DFFSX1 | same pin names |
| DFFS_X2 | DFFSX4 | same pin names |
| DFF_X1 | DFFX1 | same pin names |
| DFF_X2 | DFFX2 | same pin names |
| DLL_X1 | TLATNX1 | same pin names |
| FA_X1 | ADDFX1 | same pin names |
| FILLCELL_X1 | *(removed – physical only)* | |
| FILLCELL_X16 | *(removed – physical only)* | |
| FILLCELL_X2 | *(removed – physical only)* | |
| FILLCELL_X32 | *(removed – physical only)* | |
| FILLCELL_X4 | *(removed – physical only)* | |
| FILLCELL_X8 | *(removed – physical only)* | |
| HA_X1 | ADDHX1 | same pin names |
| INV_X1 | INVX1 | ZN→Y |
| INV_X16 | INVX16 | ZN→Y |
| INV_X2 | INVX2 | ZN→Y |
| INV_X32 | INVX20 | ZN→Y |
| INV_X4 | INVX4 | ZN→Y |
| INV_X8 | INVX8 | ZN→Y |
| LOGIC0_X1 | TIELO | Z→Y |
| LOGIC1_X1 | TIEHI | Z→Y |
| MUX2_X1 | MX2X1 | S→S0, Z→Y |
| MUX2_X2 | MX2X2 | S→S0, Z→Y |
| NAND2_X1 | NAND2X1 | A1→A, A2→B, ZN→Y |
| NAND2_X2 | NAND2X2 | A1→A, A2→B, ZN→Y |
| NAND2_X4 | NAND2X4 | A1→A, A2→B, ZN→Y |
| NAND3_X1 | NAND3X1 | A1→A, A2→B, A3→C, ZN→Y |
| NAND3_X2 | NAND3X2 | A1→A, A2→B, A3→C, ZN→Y |
| NAND3_X4 | NAND3X4 | A1→A, A2→B, A3→C, ZN→Y |
| NAND4_X1 | NAND4X1 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| NAND4_X2 | NAND4X2 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| NAND4_X4 | NAND4X4 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| NOR2_X1 | NOR2X1 | A1→A, A2→B, ZN→Y |
| NOR2_X2 | NOR2X2 | A1→A, A2→B, ZN→Y |
| NOR2_X4 | NOR2X4 | A1→A, A2→B, ZN→Y |
| NOR3_X1 | NOR3X1 | A1→A, A2→B, A3→C, ZN→Y |
| NOR3_X2 | NOR3X2 | A1→A, A2→B, A3→C, ZN→Y |
| NOR3_X4 | NOR3X4 | A1→A, A2→B, A3→C, ZN→Y |
| NOR4_X1 | NOR4X1 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| NOR4_X2 | NOR4X2 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| NOR4_X4 | NOR4X4 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| OAI211_X1 | OAI211X1 | A→B0, B→C0, C1→A0, C2→A1, ZN→Y |
| OAI211_X2 | OAI211X2 | A→B0, B→C0, C1→A0, C2→A1, ZN→Y |
| OAI211_X4 | OAI211X4 | A→B0, B→C0, C1→A0, C2→A1, ZN→Y |
| OAI21_X1 | OAI21X1 | A→B0, B1→A0, B2→A1, ZN→Y |
| OAI21_X2 | OAI21X2 | A→B0, B1→A0, B2→A1, ZN→Y |
| OAI21_X4 | OAI21X4 | A→B0, B1→A0, B2→A1, ZN→Y |
| OAI221_X1 | OAI221X1 | A→C0, B1→A0, B2→A1, C1→B0, C2→B1, ZN→Y |
| OAI221_X2 | OAI221X2 | A→C0, B1→A0, B2→A1, C1→B0, C2→B1, ZN→Y |
| OAI221_X4 | OAI221X4 | A→C0, B1→A0, B2→A1, C1→B0, C2→B1, ZN→Y |
| OAI222_X1 | OAI222X1 | A1→A0, A2→A1, B1→B0, B2→B1, C1→C0, C2→C1, ZN→Y |
| OAI222_X2 | OAI222X2 | A1→A0, A2→A1, B1→B0, B2→B1, C1→C0, C2→C1, ZN→Y |
| OAI22_X1 | OAI22X1 | A1→A0, A2→A1, B1→B0, B2→B1, ZN→Y |
| OAI22_X2 | OAI22X2 | A1→A0, A2→A1, B1→B0, B2→B1, ZN→Y |
| OAI22_X4 | OAI22X4 | A1→A0, A2→A1, B1→B0, B2→B1, ZN→Y |
| OAI33_X1 | OAI33X1 | A1→A0, A2→A1, A3→A2, B1→B0, B2→B1, B3→B2, ZN→Y |
| OR2_X1 | OR2X1 | A1→A, A2→B, ZN→Y |
| OR2_X2 | OR2X2 | A1→A, A2→B, ZN→Y |
| OR2_X4 | OR2X4 | A1→A, A2→B, ZN→Y |
| OR3_X1 | OR3X1 | A1→A, A2→B, A3→C, ZN→Y |
| OR3_X2 | OR3X2 | A1→A, A2→B, A3→C, ZN→Y |
| OR3_X4 | OR3X4 | A1→A, A2→B, A3→C, ZN→Y |
| OR4_X1 | OR4X1 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| OR4_X2 | OR4X2 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| OR4_X4 | OR4X4 | A1→A, A2→B, A3→C, A4→D, ZN→Y |
| SDFFRS_X1 | SDFFSRX1 | same pin names |
| SDFFRS_X2 | SDFFSRX2 | same pin names |
| SDFFR_X1 | SDFFRX1 | same pin names |
| SDFFR_X2 | SDFFRX2 | same pin names |
| SDFFS_X2 | SDFFSX2 | same pin names |
| SDFF_X1 | SDFFX1 | same pin names |
| SDFF_X2 | SDFFX2 | same pin names |
| TAPCELL_X1 | *(removed – physical only)* | |
| XNOR2_X1 | XNOR2X1 | ZN→Y |
| XNOR2_X2 | XNOR2X2 | ZN→Y |
| XOR2_X1 | XOR2X1 | Z→Y |
| XOR2_X2 | XOR2X2 | Z→Y |

Sequential cells keep identical pin names (D, SI, SE, CK, RN, SN, Q, QN, GN).
DFFRS/SDFFRS map to DFFSRX/SDFFSRX. These differ only when reset and set are asserted together: Nangate gives Q=0, QN=0, while GPDK gives Q=1, QN=0.
DFFS_X2 maps to DFFSX4 because slow.lib has no DFFSX2.
