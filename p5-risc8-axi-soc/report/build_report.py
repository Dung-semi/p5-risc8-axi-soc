"""build_report.py - writes the P5 capstone report (Word) from the project evidence.
usage: python build_report.py <out.docx>"""
import sys, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

P = os.path.expanduser("~/p5-risc8-axi-soc/report_figs")
GW = os.path.join(P, "gtkwave_cropped")
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
FONT = "Cambria"

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.3)
sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.2)
TEXT_W = Cm(21.0 - 4.6)

st = doc.styles
st["Normal"].font.name = FONT
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st["Normal"].font.size = Pt(11)
st["Normal"].paragraph_format.space_after = Pt(6)
st["Normal"].paragraph_format.line_spacing = 1.12
for lvl, size, before in ((1, 16, 18), (2, 13, 12), (3, 11.5, 10)):
    s = st[f"Heading {lvl}"]
    s.font.name = FONT; s.font.size = Pt(size); s.font.bold = True; s.font.italic = False
    s.font.color.rgb = NAVY
    s.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = s.element.rPr.rFonts
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT)
    s.paragraph_format.space_before = Pt(before); s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True

fig_n = [0]; tab_n = [0]


def para(text="", bold=False, italic=False, size=None, align=None, after=None, color=None, style=None):
    p = doc.add_paragraph(style=style)
    if text:
        add_runs(p, text, bold=bold, italic=italic, size=size, color=color)
    if align is not None:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def add_runs(p, text, bold=False, italic=False, size=None, color=None):
    """**bold** and `code` inline markup."""
    import re
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        r = p.add_run(part.strip("*`") if part[:2] == "**" or part[:1] == "`" else part)
        r.bold = bold or part.startswith("**")
        r.italic = italic
        if part.startswith("`"):
            r.font.name = "Consolas"; r.font.size = Pt(9.5)
        elif size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return p


def body(text):
    p = para(text); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        add_runs(p, it)
        p.paragraph_format.space_after = Pt(3)


def numbered(items):
    for it in items:
        p = doc.add_paragraph(style="List Number")
        add_runs(p, it)
        p.paragraph_format.space_after = Pt(3)


def caption(kind, text):
    if kind == "Figure":
        fig_n[0] += 1; n = fig_n[0]
    else:
        tab_n[0] += 1; n = tab_n[0]
    p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{kind} {n}: "); r.bold = True; r.font.size = Pt(9.5)
    r = p.add_run(text); r.font.size = Pt(9.5); r.italic = True
    p.paragraph_format.space_after = Pt(10)
    if kind == "Table":
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_after = Pt(4)
    return n


def small(path, maxw=2000):
    """resized copy (keeps the .docx small); very wide schematics keep more pixels"""
    from PIL import Image
    cache = os.path.expanduser("~/p5-risc8-axi-soc/report/img"); os.makedirs(cache, exist_ok=True)
    out = os.path.join(cache, os.path.basename(path))
    im = Image.open(path)
    if im.width > maxw:
        im = im.convert("RGB").resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    if "layout_" in path:                       # photo-like layout images: JPEG
        out = out[:-4] + ".jpg"; im.convert("RGB").save(out, quality=88)
    else:                                        # screenshots / diagrams: 256-colour PNG
        im.convert("RGB").quantize(256).save(out, optimize=True)
    return out


def figure(path, text, width_cm=16.4):
    path = small(path, 3000 if "schem" in path else 1800)
    p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))
    return caption("Figure", text)


def grid(paths, labels, text, cols=2, w_cm=7.9):
    t = doc.add_table(rows=(len(paths) + cols - 1) // cols * 2, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (pth, lab) in enumerate(zip(paths, labels)):
        r, c = (i // cols) * 2, i % cols
        p = t.cell(r, c).paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(small(pth, 1400), width=Cm(w_cm))
        q = t.cell(r + 1, c).paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.keep_with_next = True
        rr = q.add_run(lab); rr.font.size = Pt(9); rr.italic = True
    for row in t.rows:
        no_split(row)
    return caption("Figure", text)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit"); trPr.append(e)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def table(rows, widths, title=None, header=True, size=9.5):
    if title:
        caption("Table", title)
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j])
            c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
            add_runs(p, str(val), bold=(header and i == 0), size=size)
            if header and i == 0:
                shade(c, "DCE6F1")
            if i < len(rows) - 1:            # keep the table on one page
                for q in c.paragraphs:
                    q.paragraph_format.keep_with_next = True
        no_split(t.rows[i])
    para(after=4)
    return t


def code(lines):
    t = doc.add_table(rows=1, cols=1); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0); c.width = TEXT_W; shade(c, "F4F6F8"); c.text = ""
    for i, ln in enumerate(lines):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        r = p.add_run(ln); r.font.name = "Consolas"; r.font.size = Pt(8.5)
    para(after=4)


def field(p, instr):
    r = p.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin"); r._r.append(a)
    b = OxmlElement("w:instrText"); b.set(qn("xml:space"), "preserve"); b.text = instr; r._r.append(b)
    c = OxmlElement("w:fldChar"); c.set(qn("w:fldCharType"), "separate"); r._r.append(c)
    r2 = p.add_run("(right-click → Update Field)")
    d = OxmlElement("w:fldChar"); d.set(qn("w:fldCharType"), "end"); r2._r.append(d)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


H = doc.add_heading

# ============================================================== cover
for _ in range(2):
    para()
para("FPT UNIVERSITY HO CHI MINH CITY", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("SEMICONDUCTOR IC DESIGN MAJOR", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
para("P5 CAPSTONE PROJECT REPORT", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=14, color=NAVY)
para("A RISC8 Five-Stage Pipelined SoC with AMBA AXI4-Lite and APB", bold=True, size=20,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=6, color=NAVY)
para("From RTL to GDSII on the SkyWater 130 nm process", size=14, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
para("Capstone of the series P1 → P5: 4-bit CPU · RISC8 pipeline · Timer & SAR ADC · UART ASIC · AMBA SoC",
     size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=40)
cov = [("Student", "Lê Kỳ Dũng"), ("Student ID", "SE190745"),
       ("Design flow", "Icarus Verilog 12 · Yosys 0.62 · OpenSTA 2.7 · OpenROAD · LibreLane 3.0.17"),
       ("Technology", "SkyWater SKY130A, sky130_fd_sc_hd standard cells"),
       ("Clock target", "100 MHz (10 ns), signoff at all 9 PVT corners"),
       ("Submission date", "December 2026")]
t = doc.add_table(rows=len(cov), cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (k, v) in enumerate(cov):
    t.cell(i, 0).width = Cm(4.2); t.cell(i, 1).width = Cm(10.5)
    t.cell(i, 0).text = ""; t.cell(i, 1).text = ""
    add_runs(t.cell(i, 0).paragraphs[0], k, bold=True)
    add_runs(t.cell(i, 1).paragraphs[0], v)
for _ in range(6):
    para()
para("HO CHI MINH CITY, 2026", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

# header / footer for the body
new = doc.add_section(WD_SECTION.NEW_PAGE)
new.header.is_linked_to_previous = False; new.footer.is_linked_to_previous = False
hp = new.header.paragraphs[0]; hp.text = ""
from docx.enum.text import WD_TAB_ALIGNMENT
hp.paragraph_format.tab_stops.clear_all() if hasattr(hp.paragraph_format.tab_stops, "clear_all") else None
hp.paragraph_format.tab_stops.add_tab_stop(TEXT_W, WD_TAB_ALIGNMENT.RIGHT)
add_runs(hp, "P5 Capstone: RISC8 AXI4-Lite / APB SoC\t\tLê Kỳ Dũng – SE190745", size=9, color=RGBColor(0x55, 0x55, 0x55))
fp = new.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; field(fp, "PAGE")
doc.sections[0].different_first_page_header_footer = True

# ============================================================== abstract + contents
H("Abstract", 1)
body("This report presents the capstone project (P5) of the semiconductor IC design series. The 8-bit RISC8 "
     "processor with a classic five-stage pipeline (IF, ID, EX, MEM, WB) developed in P2 is turned into a small "
     "system-on-chip: its data port becomes an **AMBA AXI4-Lite master**, an interconnect with a default "
     "decode-error slave connects it to a 16-byte data RAM, the P3 timer (PWM and input capture) and the P3 SAR ADC "
     "controller, and an **AXI4-Lite to APB bridge** serves the P4 UART and a GPIO port on the slower APB bus. "
     "The pipeline resolves data hazards by forwarding, inserts one bubble for a load-use hazard, flushes two "
     "instructions on a taken branch and freezes completely while a load or store waits for the bus.")
body("The design (20 Verilog files) was verified with a self-checking testbench and a protocol monitor that "
     "checks every AXI4-Lite and APB rule on every clock. The firmware prints \"OK\", measures the ADC input "
     "(\"625mV\", \"296mV\") and changes the PWM duty cycle from 25 % to 50 %: 1,956 instructions in 6,075 cycles "
     "(CPI 3.10) with 0 protocol errors. Five ON/OFF experiments quantify the cost of disabling forwarding "
     "(CPI 4.03) and of bus wait states (3.20–3.73). The design was then taken through the complete open-source "
     "ASIC flow: synthesis to 3,347 Sky130 cells, pre-layout STA (setup +2.61 ns at 100 MHz), formal equivalence "
     "(781/781 points proven), gate-level simulation of both the synthesized and the routed netlist, and "
     "place-and-route with LibreLane. The final 301 × 312 µm layout meets timing at **all nine PVT corners** "
     "(worst setup +0.639 ns at the slow corner, worst hold +0.108 ns at the fast corner) with 0 DRC, 0 LVS and "
     "0 antenna violations, after two documented configuration changes. A 200 MHz run shows where the design "
     "stops meeting timing (−2.86 ns at the slow corner).")
para("Keywords: AMBA, AXI4-Lite, APB, VALID/READY handshake, five-stage pipeline, SoC, static timing analysis, "
     "equivalence checking, gate-level simulation, OpenROAD, LibreLane, Sky130, GDSII.", italic=True, size=10)
page_break()
para("Contents", bold=True, size=16, color=NAVY, after=8)
field(para(), 'TOC \\o "1-2" \\h \\z \\u')
page_break()

# ============================================================== 1 introduction
H("1  Introduction", 1)
H("1.1  Motivation", 2)
body("A processor alone is not a product. In a real chip the CPU, memories and peripherals are connected by a "
     "standard on-chip bus so that blocks designed by different teams, or bought as IP, can be connected without "
     "redesign. ARM's AMBA family is the de-facto standard for this: AXI for high-performance paths and APB for "
     "simple, low-power peripheral registers. Building a small SoC around a standard bus, and carrying it all the "
     "way to a layout that passes signoff, is therefore the natural final step after designing the individual "
     "blocks in the earlier projects.")
H("1.2  The capstone series P1 → P5", 2)
body("P5 reuses and connects the results of the four previous projects. Table 1 summarizes each of them.")
table([
    ["Project", "Topic", "Key result", "Reused in P5"],
    ["P1", "4-bit RISC CPU datapath, 3-stage pipeline, 12 instructions (Vivado, Artix-7)",
     "88 / 88 self-checking tests passed; < 1 % of the FPGA", "datapath & pipeline concepts"],
    ["P2", "RISC8 8-bit CPU, 5-stage pipeline, 16 instructions, forwarding / stall / flush (Vivado)",
     "CPI 1.50 on a 34-instruction test; 240 LUT, 186 FF; WNS +1.747 ns at 100 MHz (~121 MHz)", "CPU pipeline, ISA, ALU, register file"],
    ["P3", "16-bit timer (PWM, capture) and 8-bit SAR ADC controller as memory-mapped peripherals (Vivado)",
     "146-instruction firmware, 20 / 20 checks passed, CPI 1.62", "gp_timer, adc_sar, adc_to_bcd"],
    ["P4", "RISC8 + UART taken from RTL to GDSII (Sky130, LibreLane)",
     "die 178 × 189 µm, LEC 306/306, GLS passed, tt signoff met (ss setup −2.76 ns)", "uart_tx, uart_rx, ASIC flow & scripts"],
    ["P5", "RISC8 5-stage SoC on AXI4-Lite + APB, RTL to GDSII",
     "CPI 3.10, 0 protocol errors, LEC 781/781, all 9 corners met at 100 MHz", "this report"],
], [1.4, 5.0, 6.0, 4.0], title="The capstone series and what P5 takes from each project.", size=9)
H("1.3  Objectives", 2)
numbered([
    "Replace the CPU's private data-memory port with an AXI4-Lite master and connect RAM, timer and ADC as AXI4-Lite slaves.",
    "Add an AXI4-Lite to APB bridge and attach the UART and a GPIO port as APB slaves.",
    "Keep the pipeline correct when the bus is slow: freeze the whole pipeline while a load or store waits.",
    "Prove protocol correctness with an independent monitor and measure performance with ON/OFF experiments.",
    "Complete the ASIC flow: synthesis, STA, LEC, gate-level simulation, place-and-route and signoff at 100 MHz.",
])
H("1.4  Report organization", 2)
body("Section 2 explains the AMBA protocols. Section 3 describes the SoC architecture and Section 4 the bus "
     "components and peripherals. Section 5 presents functional verification and the waveforms, Section 6 the "
     "performance experiments. Sections 7 to 9 cover synthesis, timing and equivalence checking, gate-level "
     "simulation and physical design. Section 10 discusses the results and Section 11 concludes.")

# ============================================================== 2 background
H("2  Background: the AMBA AXI4-Lite and APB protocols", 1)
H("2.1  The VALID / READY handshake", 2)
body("Every AXI channel uses the same two-wire handshake. The source drives the information (address, data or "
     "response) and raises **VALID**; the destination raises **READY** when it can accept. A transfer happens on "
     "the rising clock edge where **VALID and READY are both 1**. Two rules make the protocol safe:")
bullets([
    "Once VALID is raised, the source must keep it high, and keep the information stable, until the handshake happens. It may not withdraw a request.",
    "The source must not wait for READY before raising VALID (otherwise both sides could wait for each other forever). The destination may wait for VALID before raising READY.",
])
body("If READY is high before VALID, the transfer takes place in the first cycle in which VALID rises; if VALID "
     "comes first, the source simply waits. When both stay high, one transfer happens on every edge.")
H("2.2  AXI4-Lite: five independent channels", 2)
body("AXI4-Lite is the register-access subset of AXI4: no bursts, one 32-bit data beat per transaction. It has "
     "five channels, each with its own VALID/READY pair (Table 2).")
table([
    ["Channel", "Direction", "Main signals", "Meaning"],
    ["AW  write address", "master → slave", "AWADDR, AWPROT, AWVALID, AWREADY", "where to write"],
    ["W   write data", "master → slave", "WDATA[31:0], WSTRB[3:0], WVALID, WREADY", "what to write; WSTRB selects the bytes"],
    ["B   write response", "slave → master", "BRESP[1:0], BVALID, BREADY", "OKAY (00), SLVERR (10) or DECERR (11)"],
    ["AR  read address", "master → slave", "ARADDR, ARPROT, ARVALID, ARREADY", "where to read"],
    ["R   read data", "slave → master", "RDATA[31:0], RRESP[1:0], RVALID, RREADY", "the data and its response"],
], [3.3, 2.7, 6.0, 4.4], title="The five AXI4-Lite channels.", size=9)
body("A write uses three channels (AW, W, then B) and a read uses two (AR, then R). Because reads and writes use "
     "separate channels they are independent. The 8-bit CPU writes one byte: the master copies the byte to all "
     "four lanes of WDATA and sets only the WSTRB bit of the addressed lane (address bits [1:0]).")
H("2.3  APB: a simple two-phase peripheral bus", 2)
body("APB has no channels and no pipelining. Every transfer takes at least two clock cycles:")
bullets([
    "**SETUP** (1 cycle): PSELx = 1, PENABLE = 0; PADDR, PWRITE and PWDATA are valid.",
    "**ACCESS** (1 or more cycles): PENABLE = 1. The transfer completes on the edge where PSEL, PENABLE and **PREADY** are all 1. A slow slave holds PREADY low to add wait states; read data (PRDATA) is sampled at that edge.",
])
body("APB costs very little logic, which is why simple peripherals such as a UART or GPIO sit on APB behind a single "
     "bridge, while the memory and the timing-critical blocks are on AXI.")
H("2.4  Why a bus freeze is needed in the pipeline", 2)
body("In P2 the data memory answered in the same cycle, so the MEM stage always took one cycle. On AXI4-Lite a "
     "load needs at least two handshakes (AR then R) and an APB access through the bridge needs more. While a load "
     "or store in MEM waits for its handshake, nothing in the pipeline may move, otherwise younger instructions "
     "would overtake it. P5 therefore adds a global **freeze** signal that holds every pipeline register.")

# ============================================================== 3 architecture
H("3  System architecture", 1)
H("3.1  Block diagram", 2)
figure(os.path.join(P, "soc_block_diagram_tb.png"), width_cm=13.5, text=
       "Block diagram of risc8_soc_top: the CPU, the AXI4-Lite master, the interconnect with its four slaves and the APB side.")
body("The program ROM is connected directly to the IF stage (Harvard architecture, as in P2). All data accesses "
     "(LD/ST) go through `axil_master`, which turns the CPU's request into AXI4-Lite transactions. The "
     "interconnect decodes the address and steers only the VALID signals; the address and write data go to every "
     "slave. Each path (write and read) remembers which slave it is talking to from the address handshake until "
     "the response handshake, so the response always comes back from the right slave.")
H("3.2  Memory map", 2)
table([
    ["Address", "Slave", "Bus", "Contents"],
    ["0x00 – 0x0F", "axil_ram", "AXI4-Lite", "16-byte data RAM"],
    ["0x10 – 0x13", "axil_adc", "AXI4-Lite", "ADC control, status, data (P3 base 0x10)"],
    ["0x30 – 0x3A", "axil_timer", "AXI4-Lite", "timer CTRL, PSC, CNT, TOP, CMP, CAP, STATUS (P3 base 0x30)"],
    ["0xE0", "apb_gpio", "APB (via bridge)", "8-bit output port gpio_out"],
    ["0xF0 / 0xF4 / 0xF8", "apb_uart", "APB (via bridge)", "TXDATA / STATUS (bit0 tx_busy, bit1 rx_valid) / RXDATA"],
    ["anything else", "default slave", "AXI4-Lite", "answers DECERR (decode error)"],
], [3.4, 2.8, 3.2, 7.0], title="Memory map of the SoC (8-bit CPU address, zero-extended to 32 bits).", size=9)
H("3.3  RTL module hierarchy", 2)
table([
    ["Group", "Files", "Origin"],
    ["CPU", "risc8_pipe.v, alu.v, regfile.v, prog_rom.v", "P2 pipeline; alu / regfile from P4"],
    ["AXI4-Lite", "axil_master.v, axil_interconnect.v, axil_ram.v, axil2reg8.v", "new in P5"],
    ["Timer", "axil_timer.v (wrapper), gp_timer.v", "P3 timer"],
    ["ADC", "axil_adc.v, adc_periph.v, adc_sar.v, adc_to_bcd.v", "P3 SAR ADC"],
    ["APB", "axil2apb.v, apb_uart.v, apb_gpio.v, uart_tx.v, uart_rx.v", "bridge new; UART from P4"],
    ["Top", "risc8_soc_top.v", "new in P5"],
    ["Verification", "tb/tb_soc.v (self-checking), tb/amba_checker.v (protocol monitor)", "new in P5"],
], [2.6, 9.0, 4.8], title="The 20 RTL files and where they come from.", size=9)
figure(os.path.join(P, "schem_top.png"),
       "Yosys schematic of the whole chip (top level): every sub-module as a box with all its connections.", 16.4)
H("3.4  The five-stage pipeline with a bus", 2)
body("The CPU keeps the P2 organization and the same 16-bit instruction set (eight 8-bit registers). Hazards "
     "are handled in hardware so the program needs no NOPs:")
bullets([
    "**Data hazards:** forwarding from EX/MEM and MEM/WB to EX, plus a write-through bypass from WB to ID.",
    "**Load-use hazard:** one bubble is inserted into EX (stall_id = 1 for one cycle).",
    "**Branch / JMP:** decided in EX; if taken, IF/ID and ID/EX are flushed (2-cycle penalty).",
    "**Bus wait:** while a LD/ST in MEM waits for its AXI handshake, freeze = 1 holds every pipeline register.",
])
body("A compile-time switch `NO_FORWARDING` disables forwarding so that the hazard unit has to stall until the "
     "value is in the register file; it is used in the experiments of Section 6.")

# ============================================================== 4 components
H("4  Bus components and peripherals", 1)
H("4.1  AXI4-Lite master", 2)
body("`axil_master` waits for a request from MEM (dreq). For a store it raises AWVALID and WVALID together "
     "(with the byte replicated on all lanes and one WSTRB bit set), waits for both handshakes, then accepts the "
     "B response. For a load it raises ARVALID, then accepts R and returns the addressed byte. It signals ddone "
     "to release the pipeline freeze, and sets bus_err if the response is not OKAY. In the normal case a store "
     "takes 4 clocks and a load 3 clocks, which explains why bus freeze is the largest source of lost cycles.")
H("4.2  Interconnect and default slave", 2)
body("The interconnect connects one master to four slaves. A write that hits no slave is accepted by the "
     "built-in default slave, which answers DECERR on B; a read answers DECERR on R. This guarantees that "
     "every transaction gets a response, so a wrong address can never hang the CPU.")
H("4.3  axil2reg8 adapter", 2)
body("The P3 timer and ADC have a simple 8-bit register port (one-cycle read/write). `axil2reg8` accepts an "
     "AXI4-Lite transaction, performs one 8-bit register access selected by WSTRB / the address, and returns the "
     "OKAY response. The peripheral cores themselves did not need to change.")
H("4.4  AXI4-Lite to APB bridge", 2)
figure(os.path.join(P, "schem_axil2apb.png"),
       "Yosys RTL schematic of the AXI4-Lite → APB bridge (axil2apb): state register, address and data latches, PSEL decode.", 16.4)
body("The bridge is a small state machine: IDLE → SETUP → ACCESS → RESPONSE. In SETUP it drives PADDR, PWRITE, "
     "PWDATA and the PSEL of the addressed slave (GPIO at 0xE0, UART at 0xF0–0xF8). In ACCESS it raises PENABLE "
     "and waits for PREADY. It then returns B (write) or R with PRDATA (read) on the AXI side. An APB transfer "
     "without wait states adds two cycles to the AXI transaction.")
H("4.5  Peripherals", 2)
bullets([
    "**Timer (P3):** 16-bit counter with a 2^PSC prescaler, counts 0..TOP and wraps. PWM output is high while CNT < CMP. Input capture stores CNT on an edge of cap_in and raises timer_irq. 16-bit registers are accessed as LO/HI bytes.",
    "**SAR ADC controller (P3):** 8-step binary search. It drives an external DAC (adc_dac[7:0]) and sample-and-hold (adc_sample) and reads an external comparator (adc_cmp, through a two-flip-flop synchronizer). adc_to_bcd converts the code to millivolts for printing.",
    "**UART (P4):** 8N1, CLKS_PER_BIT = 868 for 115,200 baud at 100 MHz (16 in RTL simulation to keep it fast). STATUS bit 0 = tx_busy, bit 1 = rx_valid; reading RXDATA clears rx_valid.",
    "**GPIO:** one 8-bit output register; the firmware shows the ADC code on it.",
])

# ============================================================== 5 verification
H("5  Functional verification", 1)
H("5.1  Testbench and protocol monitor", 2)
body("`tb_soc.v` models the outside world: a behavioral DAC + comparator for an analog input, a capture pulse on "
     "cap_in, a UART receiver that decodes every character on uart_tx, and a UART transmitter (task send_byte) "
     "that sends a byte to uart_rx. It checks every printed line and the GPIO value and prints TEST PASSED only "
     "if everything matches. `amba_checker.v` is attached to both buses and checks on every clock that VALID is "
     "never withdrawn before READY, that the address/data stay stable while waiting, that every request gets "
     "exactly one response, and the APB SETUP → ACCESS order.")
H("5.2  Firmware and simulation result", 2)
body("The firmware in prog_rom prints \"OK\", configures the timer for a 25 % PWM, starts ADC conversions and "
     "prints the measured voltage, reacts to a capture event, changes the duty cycle to 50 % and reports a second "
     "ADC value. The RTL simulation output (Icarus Verilog) is reproduced below.")
code(['[7035000] uart_tx line 1: "OK"',
      '[23505000] uart_tx line 2: "625mV"',
      '[24100000] gpio_out = 0xa0  (ADC code 160)',
      '[31410000] pwm_out: 128 clocks high, 384 low  (duty 25 %)',
      '[31505000] timer_irq = 1 after the capture edge',
      '[41650000] pwm_out: 256 clocks high, 256 low  (duty 50 %)',
      '[60155000] uart_tx line 5: "296mV"',
      '[60850000] gpio_out = 0x4c  (ADC code 76)',
      'AXI4-Lite check: 56 writes (AW 56, W 56, B 56), 608 reads (AR 608, R 608), 0 error responses, 0 protocol errors',
      'APB check: 552 transfers, 0 wait-state cycles, 0 protocol errors',
      'Pipeline: 1956 instructions in 6075 cycles, CPI = 3.10',
      'Lost cycles: 2432 bus wait (freeze), 546 branch flush, 592 hazard stall',
      'TEST PASSED'])
body("All five UART lines, both GPIO values, both PWM duty cycles and the interrupt are correct, and the monitor "
     "found no protocol violation in 664 AXI transactions and 552 APB transfers. The 6,075 cycles split into 1,956 "
     "useful cycles (one per instruction), 2,432 freeze cycles, 546 flush cycles and 592 stall cycles; the "
     "remainder is pipeline fill. Bus waiting is clearly the dominant cost.")

H("5.3  Waveforms", 2)
body("All waveforms below are GTKWave screenshots of the RTL simulation (clock period 10 ns). Each one was saved "
     "as its own GTKWave file (gtkw/*.gtkw) so it can be reopened with exactly the same signals and time window.")

H("AXI4-Lite write", 3)
figure(os.path.join(GW, "J19_axi_write.png"), "AXI4-Lite writes: the CPU programs the timer registers 0x34–0x37.")
body("Each write starts with AWVALID and WVALID raised together; the slave answers AWREADY and WREADY in the same "
     "cycle, so both handshakes happen on one edge. One cycle later BVALID and BREADY are both 1 with BRESP = 00 "
     "(OKAY), which completes the write. WSTRB walks 1 → 2 → 4 → 8 as the address goes 0x34 → 0x37: only the "
     "byte lane addressed by bits [1:0] is written, while WDATA carries the byte on all four lanes (FFFFFFFF, "
     "00000000, 40404040, …). These four writes set TOP = 0x00FF and CMP = 0x0040, i.e. 25 % PWM.")
H("AXI4-Lite read", 3)
figure(os.path.join(GW, "J20_axi_read.png"), "AXI4-Lite reads of the ADC: STATUS (0x13) then DATA (0x10).")
body("ARVALID and ARREADY meet on one edge (address handshake), then RVALID and RREADY meet one cycle later "
     "(data handshake) with RRESP = 00. The first read returns 01010101 (STATUS byte 0x01 = conversion done, "
     "replicated on the four lanes) and the second returns A0A0A0A0, the ADC code 0xA0 = 160.")
H("APB write through the bridge", 3)
figure(os.path.join(GW, "J21_apb_write.png"), "AXI write to 0xF0 is turned into an APB write to the UART TXDATA register.")
body("The CPU stores 'O' (0x4F) to 0xF0. After the AW/W handshake (255–265 ns) the bridge enters SETUP: PSEL_uart = 1, "
     "PENABLE = 0, PADDR = 0xF0, PWRITE = 1, PWDATA = 4F4F4F4F. In the next cycle it enters ACCESS (PENABLE = 1); "
     "PREADY is 1, so the transfer completes at 285 ns. Only then does the bridge return BVALID to the AXI side. "
     "The APB transfer takes exactly two cycles, as the protocol defines.")
H("APB read through the bridge", 3)
figure(os.path.join(GW, "J25_apb_read.png"), "AXI read of 0xF4 becomes an APB read of the UART STATUS register.")
body("The AR handshake (315–325 ns) is followed by SETUP with PWRITE = 0 and PADDR = 0xF4, then ACCESS with "
     "PENABLE = 1. PRDATA = 00000001 (tx_busy = 1) is sampled at the end of ACCESS and returned as RDATA with RVALID "
     "at 345 ns. The CPU polls this register until tx_busy returns to 0 before it sends the next character.")
H("Pipeline: freeze, stall and flush", 3)
figure(os.path.join(GW, "J22_pipeline.png"), "Inside the pipeline: pc, the instruction in ID, the opcodes in EX and MEM, and the hazard signals.")
body("freeze is high while a load or store in MEM waits for the bus: pc, fd_instr, de_op and em_op all hold their "
     "values and retire stays low. stall_id = 1 for one cycle shows a load-use bubble (a 0 opcode enters EX). "
     "ex_take = 1 at about 355 ns is a taken branch decided in EX: the two younger instructions are flushed and pc "
     "jumps back to 0x09. retire pulses once for every instruction that completes.")
H("UART transmit", 3)
figure(os.path.join(GW, "J26_uart_tx.png"), "UART TX: the character 'O' (0x4F) leaves on uart_tx as one 8N1 frame.")
body("After the APB write of 0x4F, tx_busy rises and uart_tx sends a start bit (0), the eight data bits LSB first "
     "(1,1,1,1,0,0,1,0) and a stop bit (1). In the RTL simulation each bit lasts 16 clocks (160 ns), so the frame "
     "takes 1.6 µs. Meanwhile the CPU polls STATUS (the regular psel_uart pulses); when tx_busy drops it writes the "
     "next character 'K' (0x4B). In the real design and in gate-level simulation a bit lasts 868 clocks (8.68 µs).")
H("UART receive", 3)
figure(os.path.join(GW, "J27_uart_rx.png"), "UART RX: the testbench sends 0x80 on uart_rx; rx_valid rises and STATUS changes.")
body("The testbench sends 0x80: a start bit, seven 0 data bits and a 1 (bit 7), then the stop bit. At the middle "
     "of the stop bit the receiver sets rx_valid and rx_byte = 0x80. The value the CPU reads from STATUS changes "
     "from 1 to 3 (tx_busy and rx_valid), which tells the firmware a byte is waiting in RXDATA.")
H("Timer: counter, PWM and capture interrupt", 3)
figure(os.path.join(GW, "J23_timer.png"), "Timer: counter sawtooth (analog view), PWM output, capture input and interrupt.")
body("The counter ramps from 0 to TOP = 255 and wraps; with PSC = 1 one period is 512 clocks (5.12 µs). pwm_out is "
     "high while CNT < CMP = 64, i.e. 128 clocks out of 512 = 25 %. The rising edge of cap_in at about 31.5 µs "
     "stores the counter in CAP and raises timer_irq, as the testbench checks.")
H("PWM duty-cycle change", 3)
figure(os.path.join(GW, "J28_pwm.png"), "PWM: after the CPU writes a new compare value, the duty cycle changes from 25 % to 50 %.")
body("The first periods show 25 % duty. After the firmware writes CMP = 0x0080 over AXI (the write bursts visible "
     "on awaddr / wdata), the high time doubles to 256 of 512 clocks: 50 %. The new value takes effect at the "
     "next period, so no glitch appears on pwm_out.")
H("SAR ADC conversion", 3)
figure(os.path.join(GW, "J24_adc.png"), "One SAR conversion: binary search on adc_dac, comparator answers, result 160.")
body("adc_sample is high while the input is sampled. The controller then tries one bit per step on adc_dac: "
     "128 (comparator 1, keep), 192 (0, drop), 160 (1, keep), 176, 168, 164, 162, 161 (all 0, drop). After 8 steps "
     "done pulses and result = 160 = 0xA0, which matches the 0.625 V input with a 1 V reference "
     "(160 / 256 × 1000 mV = 625 mV), the value printed on the UART.")

# ============================================================== 6 experiments
H("6  Performance experiments", 1)
body("The testbench has three compile-time switches. `NO_FORWARDING` removes forwarding from the CPU; "
     "`APB_WAIT` makes the UART hold PREADY low for two extra cycles; `AXI_WAIT` makes the AXI slaves delay their "
     "READY. Every run must still print TEST PASSED with 0 protocol errors.")
table([
    ["Experiment", "CPI", "Freeze", "Flush", "Stall", "Protocol errors", "Result"],
    ["Baseline", "3.10", "2432", "546", "592", "0", "PASSED"],
    ["NO_FORWARDING", "4.03", "1869", "400", "1909", "0", "PASSED"],
    ["APB_WAIT", "3.60", "2980", "456", "501", "0", "PASSED"],
    ["AXI_WAIT", "3.20", "2559", "527", "573", "0", "PASSED"],
    ["APB_WAIT + AXI_WAIT", "3.73", "3102", "437", "483", "0", "PASSED"],
], [3.8, 1.4, 1.7, 1.6, 1.6, 2.6, 2.2], title="ON/OFF experiments: CPI and lost cycles (all runs pass).", size=9.5)
body("Without forwarding the stall count triples (592 → 1909) and CPI rises by 30 %: forwarding is the single "
     "most valuable hazard feature. Wait states increase the freeze count; APB wait states cost more than AXI "
     "wait states because the program spends most of its bus time polling the UART on APB. The design stays "
     "functionally correct in every case, which shows that the handshakes and the freeze logic are robust.")
figure(os.path.join(GW, "K26_axi_wait.png"), "AXI_WAIT experiment: ARVALID is held high until ARREADY arrives two cycles later.")
body("With wait states the master raises ARVALID at 5925 ns and keeps it (and ARADDR) stable until the slave "
     "raises ARREADY at 5945 ns, exactly as rule 2.1 requires. The read data follows one cycle later.")

# ============================================================== 7 synthesis / sta / lec / gls
H("7  Synthesis, timing and equivalence", 1)
H("7.1  Logic synthesis", 2)
body("Synthesis uses Yosys 0.62 inside the LibreLane container and maps to the sky130_fd_sc_hd library at the "
     "typical corner (25 °C, 1.80 V).")
table([
    ["Metric", "Value"],
    ["Standard cells", "3,347"],
    ["Cell area", "35,974.5 µm²"],
    ["Flip-flops", "765 (614 dfrtp_1, 128 edfxtp_1, 23 dfstp_2)"],
    ["Yosys check", "0 problems"],
], [6.0, 8.0], title="Synthesis summary (Yosys 0.62, Sky130 hd, tt corner).")
figure(os.path.join(P, "schem_adc_sar.png"),
       "Yosys RTL schematic of the SAR ADC controller: state, bit counter, one-hot trial bit, DAC and result registers, comparator synchronizer.", 16.4)
H("7.2  Timing constraints", 2)
code(["create_clock -name clk -period 10.0 [get_ports clk]",
      "set_clock_uncertainty 0.25 [get_clocks clk]",
      "set_clock_transition  0.15 [get_clocks clk]",
      "set_input_delay  2.0 -clock clk [get_ports {rst_n uart_rx cap_in adc_cmp}]",
      "set_output_delay 2.0 -clock clk [get_ports {uart_tx gpio_out[*] pwm_out timer_irq}]",
      "set_output_delay 2.0 -clock clk [get_ports {adc_dac[*] adc_sample bus_err halted}]",
      "set_driving_cell -lib_cell sky130_fd_sc_hd__inv_2 -pin Y [get_ports {rst_n uart_rx cap_in adc_cmp}]",
      "set_load 0.0334 [all_outputs]",
      "set_max_fanout 10 [current_design]"])
H("7.3  Pre-layout static timing analysis", 2)
body("OpenSTA on the synthesized netlist at 100 MHz reports **setup WNS +2.606 ns** and **hold WNS +0.114 ns** "
     "with TNS = 0: timing is met. The worst setup path starts at the interconnect's slave-select register "
     "(u_xbar.wr_sel[0]) and passes through one a211oi_1 gate that drives 100 inputs (4.91 ns of the path). Such a "
     "high-fanout net is expected before layout, where no buffers exist yet; place-and-route buffers it "
     "(post-route setup +4.93 ns). The worst hold path is the ADC comparator synchronizer cmp_sync[0] → cmp_s, a "
     "direct flip-flop to flip-flop connection, as predicted by the manual.")
H("7.4  Logic equivalence checking", 2)
body("Yosys equivalence checking (equiv_make / equiv_simple / equiv_induct) compares the RTL with the synthesized "
     "netlist: **781 of 781 equivalence points are proven, 0 unproven**. Synthesis did not change the function "
     "of the design.")
H("7.5  Gate-level simulation", 2)
body("The same testbench was run on the gate-level netlist with the real baud rate (CLKS_PER_BIT = 868, about "
     "2.8 ms of chip time) twice: on the synthesized netlist and, as an extra check, on the final routed netlist "
     "from the layout. Both print the same five UART lines, the PWM duty cycles, the interrupt and both GPIO "
     "values, and end with TEST PASSED.")

# ============================================================== 8 physical design
H("8  Physical design with LibreLane", 1)
H("8.1  Flow and configuration", 2)
body("LibreLane 3.0.17 runs the complete RTL-to-GDSII flow: synthesis, floorplan, power grid, placement, clock "
     "tree synthesis, routing, parasitic extraction, multi-corner STA, DRC (Magic and KLayout), LVS and antenna "
     "checks. Table 7 lists the configuration of the final run.")
table([
    ["Key", "Value", "Why"],
    ["CLOCK_PERIOD", "10 ns", "100 MHz target"],
    ["FP_CORE_UTIL", "50 % (manual: 60 %)", "60 % congested the global router (overflow 144, mostly met2)"],
    ["PDN", "offset 5, width 2, pitch 30 µm", "as in the manual"],
    ["GRT_ANTENNA_ITERS / MARGIN", "10 / 20", "antenna repair"],
    ["RSZ_CORNERS (added)", "nom_tt, nom_ss, max_ss, nom_ff, min_ff", "repair timing at the slow and fast corners too"],
    ["PL_TIMING_DRIVEN (added)", "true", "timing-driven placement"],
    ["RUN_POST_GRT_RESIZER_TIMING (added)", "true", "repair timing again after global routing"],
], [5.2, 4.8, 6.4], title="LibreLane configuration of the final run (config_ssfix.json). RTL and SDC are unchanged.", size=9)
H("8.2  Layout stages", 2)
grid([os.path.join(P, f) for f in ("or_floorplan.png", "or_pdn.png", "or_placement.png", "or_cts.png")],
     ["(a) floorplan", "(b) power grid (PDN)", "(c) placement", "(d) clock tree (CTS)"],
     "Layout stages in OpenROAD: (a) die, core and rows; (b) met4/met5 power straps on a 30 µm pitch; "
     "(c) placed standard cells; (d) clock tree: 94 clock buffers (green) drive the 765 flip-flops, skew 0.052 ns.")
H("8.3  Two problems and how they were solved", 2)
body("**Routing congestion.** With the manual's FP_CORE_UTIL = 60 % the global router stopped with congestion "
     "(total overflow 144, mostly on met2). The P5 design is about 2.4 times larger than P4 and has wide 32-bit "
     "buses fanning out from the interconnect. Lowering the target utilization to 50 % gave a 301 × 312 µm die "
     "and the flow completed (final utilization 63 % of the core).")
body("**Slow-corner setup violation.** The first complete run met all targets at the typical corner (setup "
     "+4.28 ns) but failed at the slow corner (ss, 100 °C, 1.60 V) by −0.565 ns: a path from the decoded instruction "
     "through the hazard logic to the ID/EX register was buffered with slow delay cells. The cause was that "
     "LibreLane's resizer only optimized the typical corner by default (RSZ_CORNERS empty). Adding the slow and "
     "fast corners to RSZ_CORNERS, together with timing-driven placement and a post-global-route timing repair, "
     "fixed it without touching RTL or SDC: slow-corner setup became **+0.639 ns**.")
H("8.4  Signoff results", 2)
table([
    ["Corner", "Setup WNS (ns)", "Hold WNS (ns)", "Setup / hold violations", "Max slew / cap"],
    ["nom_tt_025C_1v80", "4.985", "0.319", "0 / 0", "0 / 0"],
    ["min_tt_025C_1v80", "5.048", "0.317", "0 / 0", "0 / 0"],
    ["max_tt_025C_1v80", "4.929", "0.322", "0 / 0", "0 / 0"],
    ["nom_ss_100C_1v60", "0.704", "0.876", "0 / 0", "9 / 1"],
    ["min_ss_100C_1v60", "0.776", "0.871", "0 / 0", "9 / 1"],
    ["max_ss_100C_1v60", "0.639", "0.883", "0 / 0", "10 / 2"],
    ["nom_ff_n40C_1v95", "5.917", "0.110", "0 / 0", "0 / 0"],
    ["min_ff_n40C_1v95", "5.959", "0.108", "0 / 0", "0 / 0"],
    ["max_ff_n40C_1v95", "5.880", "0.108", "0 / 0", "0 / 0"],
], [4.6, 2.8, 2.8, 3.6, 2.6], title="Post-route timing at all nine PVT corners (100 MHz).", size=9.5)
table([
    ["Check", "Result", "Target"],
    ["Setup / hold TNS (all corners)", "0.000 / 0.000 ns", "= 0"],
    ["Clock skew", "0.052 ns", "≤ 0.100 ns"],
    ["Routing DRC / Magic DRC / KLayout DRC", "0 / 0 / 0", "0"],
    ["LVS errors", "0", "0"],
    ["Antenna violating nets", "0", "0"],
    ["Die size", "301.09 × 311.81 µm", "–"],
    ["Instances (std cells)", "14,497 (5,255)", "–"],
    ["Core utilization", "63.3 %", "–"],
    ["Wire length", "122,203 µm", "–"],
    ["Total power (tt)", "6.38 mW", "–"],
], [7.2, 5.0, 3.2], title="Signoff summary of the final layout: ALL TARGETS MET.", size=9.5)
body("The remaining design-rule counts are electrical, not timing: 37 nets exceed the max-fanout limit of 10 at "
     "every corner, and 9–10 slew and 1–2 capacitance violations exist at the slow corner only. They do not break "
     "timing in this run but should be cleaned up before a real tape-out (Section 10.3).")
H("8.5  Final layout in KLayout", 2)
grid([os.path.join(P, "or_routing.png"), os.path.join(P, "layout_full.png")],
     ["(a) detailed routing (OpenROAD)", "(b) final GDSII (KLayout)"],
     "The routed design: (a) met1–met5 routing in OpenROAD; (b) the final GDSII of risc8_soc_top in KLayout, 301 × 312 µm.")
figure(os.path.join(P, "layout_zoom.png"), "KLayout zoom on a 25 µm region: standard cells, metal tracks and vias.", 9.0)
H("8.6  Pushing the clock to 200 MHz", 2)
body("As an experiment, the same design was run with a 5 ns clock. The typical corner still passes "
     "(setup +0.259 ns), but the slow corner fails by **−2.855 ns** with 2,408 violating endpoints and TNS −1005 ns. "
     "At the slow corner the design is limited to about 1 / (10 − 0.639) ns ≈ 107 MHz, so 100 MHz is the right "
     "target for a chip that must work across all corners. 200 MHz would need architectural changes, such as "
     "registering the interconnect select signals and splitting the ID-stage hazard logic.")

# ============================================================== 9 comparison with manual
H("9  Comparison with the reference results", 1)
table([
    ["Item", "This work", "Lab manual", "Comment"],
    ["RTL simulation (CPI, cycles)", "3.10, 6,075", "3.10, 6,075", "identical"],
    ["Experiments", "3.10 / 4.03 / 3.60 / 3.20 / 3.73", "identical", "identical"],
    ["Synthesis cells / area", "3,347 / 35,974 µm²", "3,369 / 35,608 µm²", "Yosys version difference (< 1 %)"],
    ["Pre-layout setup / hold", "+2.61 / +0.11 ns", "+4.01 / +0.11 ns", "different high-fanout gate mapping"],
    ["LEC", "781 / 781", "781 proven", "identical"],
    ["Die", "301 × 312 µm", "≈ 275 × 286 µm", "utilization 50 % instead of 60 %"],
    ["Signoff", "all 9 corners met", "all corners met", "after the RSZ_CORNERS fix"],
], [4.2, 4.0, 3.6, 4.6], title="This work compared with the reference values of the lab manual.", size=9)

# ============================================================== 10 discussion
H("10  Discussion", 1)
H("10.1  Design decisions", 2)
bullets([
    "**AXI4-Lite for memory and timing peripherals, APB for slow ones.** One bridge serves all APB slaves, so adding a peripheral costs only a PSEL line and a read-data input.",
    "**A default DECERR slave.** It makes the bus robust against software bugs: every address gets an answer.",
    "**A global freeze instead of a stall per stage.** It is simple and safe for a single-issue in-order pipeline; its cost is visible in the 2,432 freeze cycles.",
    "**Reuse without modification.** The P3 and P4 cores were wrapped (axil2reg8, apb_uart) rather than rewritten, which kept their verified behavior.",
])
H("10.2  What the experiments teach", 2)
body("CPI grew from 1.50 in P2 (single-cycle memory) to 3.10 in P5 even though the pipeline is the same: the bus, "
     "not the CPU, now sets the performance. Forwarding remains essential (−23 % CPI), and the APB peripherals are "
     "the expensive ones because the firmware polls the UART.")
H("10.3  Limitations and future scope", 2)
bullets([
    "**Interrupts instead of polling:** timer_irq exists but the CPU has no interrupt input; an interrupt controller would remove most UART polling and reduce CPI.",
    "**Outstanding transactions:** allowing the next instruction to continue while a store's B response is pending (a write buffer) would hide much of the freeze time.",
    "**Higher clock:** register the interconnect select lines and pipeline the hazard logic to approach 150–200 MHz.",
    "**Design-rule clean-up:** close the remaining fanout, slew and capacitance warnings at the slow corner.",
    "**Toward tape-out:** SDF-annotated gate-level simulation, I/O pads and the Caravel harness for a Sky130 shuttle, scan insertion (DFT), IR-drop analysis, and an analog DAC + comparator to complete the ADC on chip.",
    "**Verification:** constrained-random AXI/APB tests with functional coverage (UVM) and formal properties for the handshake rules.",
])

# ============================================================== 11 conclusion
H("11  Conclusion", 1)
body("The capstone project combined the results of P1 to P4 into a working system-on-chip. The RISC8 five-stage "
     "pipeline was connected to an AMBA AXI4-Lite interconnect with RAM, timer and SAR ADC slaves, and through an "
     "AXI4-Lite to APB bridge to a UART and a GPIO port. Simulation with an independent protocol monitor showed "
     "correct operation and 0 protocol errors in more than 1,200 bus transfers; five experiments quantified the "
     "effect of forwarding and of bus wait states. The design was then taken through the complete open-source "
     "ASIC flow: 3,347-cell synthesis, timing analysis, 781/781 equivalence proof, gate-level simulation of the "
     "synthesized and the routed netlist, and a 301 × 312 µm Sky130 layout that meets timing at all nine PVT "
     "corners at 100 MHz with no DRC, LVS or antenna violation. The two problems met on the way, routing "
     "congestion and a slow-corner setup violation, were understood and solved with documented configuration "
     "changes, leaving RTL and constraints untouched.")

H("References", 1)
for ref in [
    "[1] Arm Ltd., AMBA AXI and ACE Protocol Specification (AXI4-Lite), IHI 0022.",
    "[2] Arm Ltd., AMBA APB Protocol Specification, IHI 0024.",
    "[3] D. A. Patterson and J. L. Hennessy, Computer Organization and Design, Morgan Kaufmann.",
    "[4] SkyWater Technology, SKY130 PDK documentation, skywater-pdk.readthedocs.io.",
    "[5] LibreLane documentation, librelane.readthedocs.io; OpenROAD project, theopenroadproject.org.",
    "[6] C. Wolf, Yosys Open SYnthesis Suite manual.",
    "[7] Course lab manual P5: RISC8 5-stage + AMBA AXI4-Lite / APB SoC (FPT University).",
    "[8] Lê Kỳ Dũng, project reports P1 (4-bit CPU), P2 (RISC8 pipeline), P3 (ADC and timer), P4 (RISC8 + UART ASIC), 2026.",
]:
    para(ref, size=10, after=3)

H("Appendix A  Reproducing the results", 1)
code(["cd ~/p5-risc8-axi-soc",
      "make sim            # RTL simulation, TEST PASSED, CPI 3.10",
      "make experiments    # the five ON/OFF experiments",
      "make synth sta lec gls gls_routed   # inside the LibreLane tool shell",
      "make flow_ssfix     # final 100 MHz layout (config_ssfix.json)",
      "make flow_200       # 200 MHz experiment",
      "make summary        # signoff at tt and ss",
      "make final          # 12 checks -> P5 FINAL CHECK: ALL PASS",
      "gtkwave gtkw/J19_axi_write.gtkw &   # one GTKWave file per waveform figure",
      "xdot report_figs/schem_top.dot &    # top-level schematic"])

doc.save(sys.argv[1])
print("saved", sys.argv[1], "figures", fig_n[0], "tables", tab_n[0])
