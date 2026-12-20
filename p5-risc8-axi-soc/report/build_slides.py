"""build_slides.py - 15-minute capstone presentation (P1-P4 one slide each, P5 elaborated).
usage: python build_slides.py <out.pptx>"""
import sys, os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

R = os.path.expanduser("~/p5-risc8-axi-soc")
F = R + "/report_figs"; GW = F + "/gtkwave_cropped"; PV = R + "/report/prev_img"; CACHE = R + "/report/slide_img"
P4F = os.path.expanduser("~/p4-risc8-uart-asic/report_figs")
os.makedirs(CACHE, exist_ok=True)

NAVY = RGBColor(0x12, 0x23, 0x3D); DEEP = RGBColor(0x0B, 0x16, 0x28); COPPER = RGBColor(0xD9, 0x82, 0x2B)
INK = RGBColor(0x1E, 0x29, 0x3B); MUTED = RGBColor(0x5B, 0x67, 0x78); LIGHT = RGBColor(0xEE, 0xF2, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF); GREEN = RGBColor(0x2E, 0x8B, 0x57); ICE = RGBColor(0xC9, 0xD8, 0xEC)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5
n_slide = [0]


def prep(path, crop=None, maxw=1900):
    out = os.path.join(CACHE, os.path.basename(path).rsplit(".", 1)[0] + ".png")
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(out)
    return out, im.width / im.height


def pic(s, path, x, y, w, h, crop=None, border=True, align="c"):
    """fit image inside box (x,y,w,h) keeping aspect"""
    p, ar = prep(path, crop)
    if w / h > ar:
        ph, pw = h, h * ar
    else:
        pw, ph = w, w / ar
    px = x + (w - pw) / 2 if align == "c" else x
    py = y + (h - ph) / 2
    sh = s.shapes.add_picture(p, Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border:
        sh.line.color.rgb = RGBColor(0xC8, 0xD0, 0xDA); sh.line.width = Pt(0.75)
    return sh


def bg(s, color):
    f = s.background.fill; f.solid(); f.fore_color.rgb = color


def text(s, x, y, w, h, runs, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False, spacing=4):
    """runs: str or list of paragraphs; paragraph = str or list of (text, {opts})"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(spacing)
        bullet = False
        if isinstance(para, str) and para.startswith("• "):
            bullet = True; para = para[2:]
        segs = [(para, {})] if isinstance(para, str) else para
        if bullet:
            segs = [("▪  ", {"color": COPPER, "bold": True})] + list(segs)
        for t, o in segs:
            r = p.add_run(); r.text = t
            r.font.size = Pt(o.get("size", size)); r.font.name = o.get("font", font)
            r.font.bold = o.get("bold", bold); r.font.italic = o.get("italic", italic)
            r.font.color.rgb = o.get("color", color)
    return tb


def box(s, x, y, w, h, fill=LIGHT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    b.fill.solid(); b.fill.fore_color.rgb = fill
    if line:
        b.line.color.rgb = line; b.line.width = Pt(1)
    else:
        b.line.fill.background()
    b.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        b.adjustments[0] = radius
    return b


def badge(s, x, y, label, d=0.62, fill=COPPER, size=15):
    c = box(s, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame; tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = p.add_run(); r.text = label; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = BODY
    return c


def slide(title, kicker=None, dark=False, notes=""):
    s = prs.slides.add_slide(BLANK); n_slide[0] += 1
    bg(s, DEEP if dark else WHITE)
    if title:
        if kicker:
            text(s, 0.6, 0.32, 10, 0.35, kicker.upper(), size=12, color=COPPER, bold=True)
        text(s, 0.6, 0.58, 12.1, 0.8, title, size=32, font=HEAD, bold=True, color=WHITE if dark else NAVY)
    # footer: slide number + name (small, muted)
    text(s, 0.6, 7.05, 6, 0.3, "Lê Kỳ Dũng · SE190745 · P5 Capstone", size=10, color=MUTED)
    text(s, 11.9, 7.05, 0.85, 0.3, str(n_slide[0]), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def cap(s, x, y, w, t, color=MUTED, size=12, align=PP_ALIGN.CENTER):
    text(s, x, y, w, 0.35, t, size=size, color=color, italic=True, align=align)


def stat(s, x, y, w, big, small, color=NAVY, bigsize=34):
    text(s, x, y, w, 0.7, big, size=bigsize, font=HEAD, bold=True, color=color)
    text(s, x, y + 0.68, w, 0.5, small, size=13, color=MUTED)


# =========================================================== 1 title
s = slide(None, dark=True, notes=
    "Good morning. I am Le Ky Dung, SE190745. Today I present my capstone: five projects that build on each other, "
    "ending with P5 — a RISC8 five-stage pipelined system-on-chip on the AMBA AXI4-Lite and APB buses, "
    "taken all the way from RTL to a GDSII layout on the SkyWater 130 nm process.")
text(s, 0.8, 1.0, 9, 0.4, "FPT UNIVERSITY HCMC  ·  SEMICONDUCTOR IC DESIGN", size=14, color=COPPER, bold=True)
text(s, 0.8, 1.7, 7.4, 2.2, "From a 4-bit CPU to an AMBA SoC on silicon", size=44, font=HEAD, bold=True, color=WHITE)
text(s, 0.8, 3.95, 7.2, 1.0, "Capstone P1 → P5  ·  RISC8 5-stage pipeline + AXI4-Lite / APB, RTL to GDSII on Sky130",
     size=18, color=ICE)
text(s, 0.8, 5.3, 7, 1.0, [[("Lê Kỳ Dũng", {"bold": True, "size": 20, "color": WHITE})],
                           [("Student ID SE190745  ·  December 2026", {"size": 15, "color": ICE})]])
pic(s, F + "/layout_full.png", 8.55, 0.9, 4.2, 5.7, border=False)
cap(s, 8.55, 6.55, 4.2, "Final P5 layout, 301 × 312 µm", color=ICE)

# =========================================================== 2 roadmap
s = slide("Five projects, one growing system", "Introduction", notes=
    "This is the roadmap. Each project reuses the previous one. P1 taught me datapath design on a 4-bit CPU. "
    "P2 scaled it to an 8-bit five-stage pipeline with hazard handling. P3 added real peripherals: a timer and a "
    "SAR ADC. P4 took a CPU through the open-source ASIC flow for the first time. P5 combines everything: the "
    "pipeline, the peripherals and the UART, connected by industry-standard AMBA buses, and taken to a layout "
    "that passes signoff at all corners. I will spend one slide on each of P1 to P4 and the rest on P5.")
steps = [("P1", "4-bit CPU", "Gate-level datapath\n3-stage pipeline\nVivado / Artix-7"),
         ("P2", "RISC8 pipeline", "8-bit, 5 stages\nforwarding, stall, flush\nCPI 1.50"),
         ("P3", "Timer + SAR ADC", "memory-mapped I/O\nPWM, capture, ADC\n20/20 checks"),
         ("P4", "UART ASIC", "first RTL → GDSII\nSky130, LibreLane\nLEC + GLS"),
         ("P5", "AMBA SoC", "AXI4-Lite + APB\nall 9 corners met\nthis talk")]
x0, wcard, gap = 0.6, 2.3, 0.15
for i, (k, t, d) in enumerate(steps):
    x = x0 + i * (wcard + gap)
    last = i == 4
    box(s, x, 2.0, wcard, 3.6, fill=NAVY if last else LIGHT)
    badge(s, x + 0.25, 2.25, k, fill=COPPER)
    text(s, x + 0.2, 3.05, wcard - 0.3, 0.5, t, size=19, font=HEAD, bold=True, color=WHITE if last else NAVY)
    text(s, x + 0.2, 3.65, wcard - 0.3, 1.8, d.split("\n"), size=14, color=ICE if last else INK)
    if not last:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + wcard - 0.02), Inches(3.65), Inches(0.19), Inches(0.3))
        a.fill.solid(); a.fill.fore_color.rgb = COPPER; a.line.fill.background()
text(s, 0.6, 6.0, 12, 0.6, [[("Outline:  ", {"bold": True, "color": NAVY}),
     ("P1–P4 recap  →  P5 architecture  →  AXI4-Lite & APB with waveforms  →  manual flow (synthesis, STA, "
      "schematic, LEC, GLS)  →  layout & signoff  →  conclusion & future scope", {})]], size=15)

# =========================================================== 3-6 P1..P4
def proj(kick, title, img, crop, captxt, stats, bullets, notes):
    s = slide(title, kick, notes=notes)
    pic(s, img, 0.6, 1.55, 7.3, 4.7, crop=crop)
    cap(s, 0.6, 6.3, 7.3, captxt)
    y = 1.6
    for big, small in stats:
        stat(s, 8.4, y, 4.4, big, small); y += 1.25
    text(s, 8.4, y + 0.05, 4.4, 6.9 - y, bullets, size=14)
    return s


proj("P1  ·  October 2026", "4-bit RISC CPU datapath from gates",
     PV + "/p1_p07_0.png", (280, 90, 1800, 900), "Vivado elaborated schematic of the 4-bit CPU (from the P1 report)",
     [("88 / 88", "self-checking tests passed"), ("12 instr.", "4 registers × 4 bit, 3-stage pipeline")],
     ["• ALU, register file, control unit built and tested one by one", "• Artix-7: < 1 % of the FPGA"],
     "P1 was a 4-bit CPU built from the gate level up: ALU, register file and control unit, then a three-stage "
     "pipeline with twelve instructions. Every block had its own self-checking testbench, 88 tests in total, all "
     "passing. The lesson that carried forward: verify each block before connecting it.")
proj("P2  ·  October 2026", "RISC8: an 8-bit five-stage pipeline",
     PV + "/p2_p15_3.png", None, "Vivado behavioral simulation of the RISC8 pipeline (from the P2 report)",
     [("CPI 1.50", "34-instruction test, 51 cycles"), ("~121 MHz", "WNS +1.747 ns at 100 MHz, 240 LUT")],
     ["• 8 registers, 16-bit instructions, Harvard", "• Forwarding, 1-cycle load-use stall, 2-cycle flush"],
     "P2 is the CPU that P5 is built on: 8-bit RISC8, five stages IF, ID, EX, MEM, WB. Data hazards are solved by "
     "forwarding, a load followed by a use costs one bubble, and a taken branch flushes two instructions. "
     "The test program ran at CPI 1.5, and on Artix-7 it closed at about 121 MHz.")
proj("P3  ·  November 2026", "Timer and SAR ADC as memory-mapped peripherals",
     PV + "/p3_p09_1.png", None, "P3 system: RISC8 core + timer/ADC peripheral block on an I/O page",
     [("20 / 20", "firmware self-checks passed"), ("CPI 1.62", "146-instruction firmware")],
     ["• 16-bit timer: PWM, input capture, IRQ", "• 8-bit SAR ADC controller + FIFO, APB wrapper"],
     "P3 gave the CPU something to control. I designed a timer with PWM and input capture, and a successive-"
     "approximation ADC controller, both as memory-mapped registers. The firmware passed all 20 checks. In P5 "
     "these same cores are reused unchanged, behind AXI4-Lite adapters.")
proj("P4  ·  November 2026", "RISC8 + UART: my first RTL-to-GDSII chip",
     P4F + "/layout_full.png", None, "P4 final layout on Sky130 (178 × 189 µm)",
     [("LEC 306/306", "equivalence proven, GLS passed"), ("200 MHz", "tt corner met; ss −2.76 ns")],
     ["• Sky130 + LibreLane: synthesis → STA → PnR", "• UART TX/RX reused directly in P5"],
     "P4 was my first complete ASIC flow: a RISC8 with a UART, synthesized with Yosys, checked with OpenSTA, proven "
     "equivalent, simulated at gate level and placed and routed with LibreLane on Sky130. It met 200 MHz at the "
     "typical corner but failed the slow corner — a lesson I fixed properly in P5.")

# =========================================================== 7 P5 architecture
s = slide("P5: the RISC8 pipeline becomes a bus master", "P5  ·  Architecture", notes=
    "Now P5. The CPU's private data port is replaced by an AXI4-Lite master. An interconnect decodes the address "
    "and connects four slaves: a 16-byte RAM, the P3 ADC, the P3 timer, and an AXI-to-APB bridge. Behind the "
    "bridge, on the slow APB bus, sit the P4 UART and a GPIO port. Any other address goes to a default slave "
    "that answers DECERR, so a wrong address can never hang the CPU. Because a bus access takes several cycles, "
    "the pipeline gets a new signal, freeze, that holds every stage while a load or store waits.")
pic(s, F + "/soc_block_diagram_tb.png", 0.6, 1.5, 6.4, 5.45)
rows = [("0x00–0x0F", "RAM 16 B", "AXI4-Lite"), ("0x10–0x13", "SAR ADC", "AXI4-Lite"),
        ("0x30–0x3A", "Timer / PWM", "AXI4-Lite"), ("0xE0", "GPIO", "APB"),
        ("0xF0–0xF8", "UART", "APB"), ("other", "DECERR slave", "AXI4-Lite")]
tbl = s.shapes.add_table(len(rows) + 1, 3, Inches(7.4), Inches(1.6), Inches(5.35), Inches(2.9)).table
for j, h in enumerate(("Address", "Slave", "Bus")):
    c = tbl.cell(0, j); c.text = h
for i, r in enumerate(rows):
    for j, v in enumerate(r):
        tbl.cell(i + 1, j).text = v
for i in range(len(rows) + 1):
    for j in range(3):
        c = tbl.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (LIGHT if i % 2 else WHITE)
        for p in c.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(14); r.font.name = BODY; r.font.bold = i == 0
                r.font.color.rgb = WHITE if i == 0 else INK
text(s, 7.4, 4.85, 5.35, 2.0, ["• 20 Verilog files; P2 CPU, P3 timer/ADC, P4 UART reused",
                               "• New: AXI master, interconnect, axil2reg8, AXI→APB bridge",
                               "• Pipeline freeze while LD/ST waits for the bus"], size=15)

# =========================================================== 8 AXI theory
s = slide("AXI4-Lite: five channels, one handshake rule", "P5  ·  AMBA AXI4-Lite", notes=
    "AXI4-Lite has five independent channels. A write uses three: AW for the address, W for the data with byte "
    "strobes, and B for the response. A read uses two: AR and R. Every channel uses the same handshake: the source "
    "raises VALID, the destination raises READY, and the transfer happens on the clock edge where both are high. "
    "Two rules matter: once VALID is high it must stay high with stable data until READY arrives, and the source "
    "must never wait for READY before raising VALID, otherwise both sides could deadlock.")
ch = [("AW", "write address", "AWADDR"), ("W", "write data", "WDATA, WSTRB"), ("B", "write response", "BRESP"),
      ("AR", "read address", "ARADDR"), ("R", "read data", "RDATA, RRESP")]
for i, (k, t, sig) in enumerate(ch):
    y = 1.65 + i * 0.98
    rd = i >= 3
    box(s, 0.6, y, 5.6, 0.82, fill=LIGHT)
    badge(s, 0.75, y + 0.1, k, d=0.62, fill=GREEN if rd else COPPER, size=14)
    text(s, 1.55, y + 0.08, 2.4, 0.7, t, size=16, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.85, y + 0.08, 2.3, 0.7, sig, size=13, color=MUTED, anchor=MSO_ANCHOR.MIDDLE, font="Consolas")
text(s, 0.6, 6.55, 5.6, 0.4, [[("Write ", {"bold": True, "color": COPPER}), ("= AW + W → B     ", {}),
                               ("Read ", {"bold": True, "color": GREEN}), ("= AR → R", {})]], size=15)
box(s, 6.7, 1.65, 6.05, 2.25, fill=NAVY)
text(s, 7.0, 1.8, 5.5, 2.0, [[("Transfer  =  VALID & READY  on a rising edge", {"bold": True, "size": 19, "color": WHITE})],
                             [("1.  VALID, once raised, stays high and the data stays stable until READY.", {"color": ICE})],
                             [("2.  The source never waits for READY before raising VALID.", {"color": ICE})],
                             [("Responses: OKAY 00 · SLVERR 10 · DECERR 11", {"color": COPPER, "bold": True})]], size=15)
pic(s, GW + "/K26_axi_wait.png", 6.7, 4.1, 6.05, 2.45)
cap(s, 6.7, 6.55, 6.05, "Rule 1 in silicon: ARVALID held 2 cycles until ARREADY (AXI_WAIT test)")

# =========================================================== 9 AXI waveforms
s = slide("AXI4-Lite write and read in simulation", "P5  ·  Waveforms", notes=
    "These are real GTKWave captures, each saved as its own GTKWave file. Top: the CPU writes the timer registers. "
    "AWVALID and WVALID rise together, the slave answers both READYs in the same cycle, and one cycle later "
    "BVALID with BRESP zero, OKAY. Notice WSTRB stepping 1, 2, 4, 8: the 8-bit CPU writes one byte lane at a time, "
    "and WDATA carries that byte on all four lanes. Bottom: two reads of the ADC — address handshake on AR, then "
    "data one cycle later on R: first the status 01, then the result A0, which is code 160.")
pic(s, GW + "/J19_axi_write.png", 0.6, 1.5, 8.6, 2.45)
pic(s, GW + "/J20_axi_read.png", 0.6, 4.25, 8.6, 2.45)
for y, h, items in ((1.5, "Write → timer 0x34–0x37", ["• AW + W handshake in the same cycle", "• B one cycle later, BRESP = OKAY",
                                                      "• WSTRB 1→2→4→8 selects the byte lane"]),
                    (4.25, "Read ← ADC 0x13, 0x10", ["• AR handshake, then R next cycle", "• 01010101 = status done",
                                                     "• A0A0A0A0 = code 160 = 625 mV"])):
    text(s, 9.5, y, 3.3, 0.45, h, size=17, bold=True, color=NAVY, font=HEAD)
    text(s, 9.5, y + 0.5, 3.3, 2.0, items, size=14)

# =========================================================== 10 APB
s = slide("APB: two phases behind one bridge", "P5  ·  AMBA APB", notes=
    "APB is much simpler: no channels, every transfer has two phases. In SETUP, PSEL is high and PENABLE low, with "
    "address, direction and write data valid. In ACCESS, PENABLE goes high and the transfer completes when PREADY "
    "is high. Top waveform: the CPU stores the letter O, 4F, to the UART at F0. After the AXI handshake the bridge "
    "does SETUP, then ACCESS, and only after PREADY does it return BVALID to the AXI side. Bottom: an APB read of "
    "the UART status at F4. PRDATA is 1, meaning the transmitter is busy, and it returns to the CPU as RDATA.")
box(s, 0.6, 1.55, 3.7, 5.15, fill=LIGHT)
text(s, 0.85, 1.7, 3.3, 5.0, [[("SETUP", {"bold": True, "color": COPPER, "size": 20})],
                              "PSEL = 1, PENABLE = 0", "PADDR, PWRITE, PWDATA valid",
                              [("ACCESS", {"bold": True, "color": COPPER, "size": 20})],
                              "PENABLE = 1", "done when PREADY = 1", "(slave may add wait states)",
                              [("Why APB?", {"bold": True, "color": NAVY, "size": 18})],
                              "tiny logic for slow registers; one bridge serves UART + GPIO"], size=15, spacing=5)
pic(s, GW + "/J21_apb_write.png", 4.6, 1.5, 8.15, 2.45)
cap(s, 4.6, 3.95, 8.15, "APB write: 'O' (0x4F) → UART TXDATA 0xF0, SETUP 265 ns, ACCESS 275 ns, B at 285 ns")
pic(s, GW + "/J25_apb_read.png", 4.6, 4.3, 8.15, 2.4)
cap(s, 4.6, 6.68, 8.15, "APB read: STATUS 0xF4 → PRDATA = 1 (tx_busy) → RDATA")

# =========================================================== 11 UART
s = slide("UART TX and RX on the APB bus", "P5  ·  Waveforms", notes=
    "Top: the byte 4F leaving the chip. One start bit, then the data bits least-significant first — 1111 0010 — "
    "and a stop bit. In RTL simulation a bit is 16 clocks so the test is fast; in the real design and in the "
    "gate-level simulation it is 868 clocks, which is 115,200 baud at 100 MHz. The repeated PSEL pulses are the "
    "CPU polling the status register. Bottom: the testbench sends 80 hex into the receiver. At the stop bit, "
    "rx_valid rises, and the status the CPU reads changes from 1 to 3.")
pic(s, GW + "/J26_uart_tx.png", 0.6, 1.5, 8.6, 2.45)
pic(s, GW + "/J27_uart_rx.png", 0.6, 4.25, 8.6, 2.45)
text(s, 9.5, 1.5, 3.3, 0.45, "TX  'O' = 0x4F", size=17, bold=True, color=NAVY, font=HEAD)
text(s, 9.5, 2.0, 3.3, 2.0, ["• start · 1111 0010 (LSB first) · stop", "• 160 ns/bit in RTL sim, 8.68 µs real",
                             "• CPU polls STATUS until tx_busy = 0"], size=14)
text(s, 9.5, 4.25, 3.3, 0.45, "RX  0x80", size=17, bold=True, color=NAVY, font=HEAD)
text(s, 9.5, 4.75, 3.3, 2.0, ["• rx_valid at the stop bit", "• rx_byte = 0x80", "• STATUS read changes 1 → 3"], size=14)

# =========================================================== 12 PWM + ADC
s = slide("PWM duty change and one SAR conversion", "P5  ·  Waveforms", notes=
    "Top: the timer. The counter runs 0 to 255 and the PWM output is high while the count is below the compare "
    "value: 64, so 25 percent. When the CPU writes 80 hex over AXI, the duty becomes 50 percent from the next "
    "period, with no glitch. Bottom: one ADC conversion. The controller does a binary search on the DAC: 128 keep, "
    "192 drop, 160 keep, then 176, 168, 164, 162, 161 all drop. The result is 160, which is 625 millivolts with "
    "a 1 volt reference, exactly what the firmware prints on the UART.")
pic(s, GW + "/J28_pwm.png", 0.6, 1.5, 8.6, 2.45)
pic(s, GW + "/J24_adc.png", 0.6, 4.25, 8.6, 2.45)
text(s, 9.5, 1.5, 3.3, 0.45, "PWM 25 % → 50 %", size=17, bold=True, color=NAVY, font=HEAD)
text(s, 9.5, 2.0, 3.3, 2.0, ["• TOP 255, PSC 1: 512-clock period", "• CMP 0x40 → 0x80 written over AXI",
                             "• takes effect next period"], size=14)
text(s, 9.5, 4.25, 3.3, 0.45, "SAR ADC: 8 steps", size=17, bold=True, color=NAVY, font=HEAD)
text(s, 9.5, 4.75, 3.3, 2.0, ["• DAC 128→192→160→176→…→161", "• result 160 = 0xA0", "• 160/256 × 1 V = 625 mV"], size=14)

# =========================================================== 13 verification + experiments
s = slide("Verification: 0 protocol errors, five experiments", "P5  ·  Results", notes=
    "The whole firmware run prints OK, measures two voltages, changes the PWM and handles the capture interrupt. "
    "An independent protocol checker watches both buses on every clock: 664 AXI transactions and 552 APB transfers, "
    "zero errors. CPI is 3.10 — higher than P2's 1.5 because the bus, not the CPU, now sets performance: 2,432 "
    "cycles are spent frozen waiting for the bus. The experiments confirm it: removing forwarding costs 30 percent, "
    "and adding APB wait states costs more than AXI wait states, because the firmware polls the UART on APB. "
    "Every experiment still passes.")
stat(s, 0.6, 1.6, 3.8, "TEST PASSED", "UART \"OK\", \"625mV\", \"296mV\"; GPIO 0xA0, 0x4C", color=GREEN, bigsize=30)
stat(s, 0.6, 2.95, 3.8, "0 errors", "664 AXI transactions + 552 APB transfers", bigsize=30)
stat(s, 0.6, 4.3, 3.8, "CPI 3.10", "1,956 instr. / 6,075 cycles", bigsize=30)
text(s, 0.6, 5.6, 3.8, 1.3, ["• freeze 2,432 · stall 592 · flush 546", "• the bus now dominates, not hazards"], size=14)
cd = CategoryChartData()
cd.categories = ["Baseline", "AXI_WAIT", "APB_WAIT", "APB+AXI\nwait", "NO_FORWARDING"]
cd.add_series("CPI", (3.10, 3.20, 3.60, 3.73, 4.03))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(4.8), Inches(1.5), Inches(8.0), Inches(5.3), cd)
c = gf.chart; c.has_legend = False
c.has_title = True; c.chart_title.text_frame.text = "CPI per experiment (all runs PASS)"
tr = c.chart_title.text_frame.paragraphs[0].runs[0]; tr.font.size = Pt(16); tr.font.bold = True; tr.font.color.rgb = NAVY; tr.font.name = BODY
pl = c.plots[0]; pl.gap_width = 70; pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = "0.00"; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(14); dl.font.bold = True; dl.font.color.rgb = INK
ser = pl.series[0]
for i in range(5):
    pt = ser.points[i]; pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = COPPER if i == 4 else (NAVY if i == 0 else RGBColor(0x7A, 0x95, 0xB8))
va = c.value_axis; va.minimum_scale = 0; va.maximum_scale = 4.5; va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = RGBColor(0xE1, 0xE6, 0xEC); va.tick_labels.font.size = Pt(12)
va.format.line.fill.background(); va.tick_labels.font.color.rgb = MUTED
ca = c.category_axis; ca.tick_labels.font.size = Pt(12); ca.tick_labels.font.color.rgb = INK

# =========================================================== 14 manual flow
s = slide("Manual flow: synthesis → STA → schematic → LEC → GLS", "P5  ·  Front-end signoff", notes=
    "Before layout I ran the manual flow step by step. Yosys synthesizes the design to 3,347 Sky130 cells with 765 "
    "flip-flops. OpenSTA with the 100 MHz constraints gives +2.6 ns setup and +0.11 ns hold. The worst setup path "
    "goes through a gate driving 100 inputs in the interconnect select — normal before layout, the router buffers "
    "it later. The worst hold path is the ADC comparator synchronizer, a flop-to-flop path. The schematic on the "
    "right is the AXI-to-APB bridge generated by Yosys. Equivalence checking proves 781 of 781 points, and the "
    "gate-level simulation of both the synthesized and the final routed netlist passes the same test.")
flow = [("1", "Synthesis", "Yosys 0.62 → 3,347 cells\n35,975 µm², 765 FF"),
        ("2", "STA (OpenSTA)", "setup +2.606 ns\nhold +0.114 ns @ 100 MHz"),
        ("3", "Schematic", "Yosys show / xdot\nbridge, ADC, whole chip"),
        ("4", "LEC", "781 / 781 points\nproven equivalent"),
        ("5", "GLS", "synth + routed netlist\nTEST PASSED, 868 clk/bit")]
for i, (k, t, d) in enumerate(flow):
    y = 1.55 + i * 1.07
    badge(s, 0.6, y + 0.12, k, d=0.6)
    text(s, 1.35, y, 2.4, 0.45, t, size=17, bold=True, color=NAVY, font=HEAD)
    text(s, 1.35, y + 0.42, 4.2, 0.65, d.split("\n"), size=13, color=INK, spacing=0)
pic(s, F + "/schem_axil2apb.png", 5.8, 1.5, 6.95, 4.55)
cap(s, 5.8, 6.1, 6.95, "Yosys schematic of the AXI4-Lite → APB bridge (state, latches, PSEL decode)")
text(s, 5.8, 6.45, 6.95, 0.45, "SDC: 10 ns clock · uncertainty 0.25 ns · I/O delay 2 ns · load 0.0334 pF · max fanout 10",
     size=12, color=MUTED, align=PP_ALIGN.CENTER)

# =========================================================== 15 layout + signoff
s = slide("Layout in KLayout: all nine PVT corners met", "P5  ·  Physical design", notes=
    "LibreLane does floorplan, power grid, placement, clock tree, routing and signoff. Two problems came up. "
    "At 60 percent utilization the router was congested, so I lowered it to 50. Then the first layout failed the "
    "slow corner by minus 0.565 ns, because the resizer only optimized the typical corner. Adding the slow and fast "
    "corners to the resizer, with timing-driven placement, fixed it without touching RTL or constraints. The final "
    "chip is 301 by 312 microns and meets timing at all nine corners: worst setup +0.639 ns at slow, worst hold "
    "+0.108 ns at fast, with zero DRC, LVS and antenna violations. A 200 MHz trial fails the slow corner by 2.9 ns, "
    "so 100 MHz is the right target.")
pic(s, F + "/layout_full.png", 0.6, 1.5, 4.1, 4.65, border=False)
cap(s, 0.6, 6.15, 4.1, "Final GDSII, 301 × 312 µm")
pic(s, F + "/layout_zoom.png", 4.9, 1.5, 2.6, 2.6, border=False)
cap(s, 4.9, 4.1, 2.6, "25 µm zoom", size=11)
pic(s, F + "/or_cts.png", 4.9, 4.45, 2.6, 1.7, border=False)
cap(s, 4.9, 6.15, 2.6, "clock tree, skew 0.052 ns", size=11)
rows = [("Corner", "Setup (ns)", "Hold (ns)"), ("tt  25 °C 1.80 V", "+4.929", "+0.317"),
        ("ss 100 °C 1.60 V", "+0.639", "+0.871"), ("ff −40 °C 1.95 V", "+5.880", "+0.108")]
tbl = s.shapes.add_table(4, 3, Inches(7.85), Inches(1.55), Inches(4.9), Inches(1.75)).table
for i, r in enumerate(rows):
    for j, v in enumerate(r):
        cl = tbl.cell(i, j); cl.text = v; cl.fill.solid()
        cl.fill.fore_color.rgb = NAVY if i == 0 else (LIGHT if i % 2 else WHITE)
        for p in cl.text_frame.paragraphs:
            for rr in p.runs:
                rr.font.size = Pt(14); rr.font.name = BODY; rr.font.bold = i == 0 or (i == 2 and j == 1)
                rr.font.color.rgb = WHITE if i == 0 else (COPPER if (i == 2 and j == 1) else INK)
cap(s, 7.85, 3.32, 4.9, "worst of min/nom/max per process corner", size=11)
text(s, 7.85, 3.75, 4.9, 3.2, [[("0 / 0 / 0", {"bold": True, "color": GREEN, "size": 20}), ("  DRC · LVS · antenna", {})],
                               [("6.38 mW", {"bold": True, "color": NAVY, "size": 20}), ("  power · 5,255 std cells", {})],
                               "• util 60 % congested → 50 %",
                               "• ss −0.565 ns → +0.639 ns via RSZ_CORNERS",
                               "• 200 MHz trial: ss −2.86 ns"], size=15, spacing=6)

# =========================================================== 16 conclusion
s = slide("Conclusion", "Wrap-up", dark=True, notes=
    "To conclude: P5 connects everything from P1 to P4 into one working system-on-chip on standard AMBA buses. "
    "It is verified by simulation with a protocol checker, by formal equivalence and by gate-level simulation of the "
    "routed netlist, and the layout meets timing at every corner with a clean physical signoff.")
cards = [("Functional", "TEST PASSED, 0 AXI/APB protocol errors, CPI 3.10, five experiments pass"),
         ("Front-end", "3,347 cells · STA +2.61 / +0.11 ns · LEC 781/781 · GLS synth + routed PASS"),
         ("Back-end", "301 × 312 µm Sky130 GDSII · all 9 corners met · 0 DRC / LVS / antenna"),
         ("Lessons", "the bus sets performance; sign off at every corner, not only typical")]
for i, (h, d) in enumerate(cards):
    x = 0.6 + (i % 2) * 6.15; y = 1.65 + (i // 2) * 2.55
    box(s, x, y, 5.95, 2.3, fill=NAVY)
    badge(s, x + 0.3, y + 0.3, str(i + 1), d=0.6)
    text(s, x + 1.1, y + 0.3, 4.6, 0.5, h, size=22, font=HEAD, bold=True, color=WHITE)
    text(s, x + 1.1, y + 0.9, 4.6, 1.3, d, size=16, color=ICE)

# =========================================================== 17 future scope
s = slide("Future scope", "Next steps", notes=
    "Future work. On the architecture side: interrupts instead of polling, and a write buffer so the CPU does not "
    "freeze on every store — both attack the 2,432 freeze cycles. Registering the interconnect select would let the "
    "clock go higher. Toward a real tape-out: SDF-annotated gate-level simulation, clean the remaining slew and "
    "fanout warnings, add pads and the Caravel harness, scan chains, and IR-drop analysis. On verification: "
    "constrained-random UVM tests with coverage and formal properties for the handshake. Thank you.")
cols = [("Performance", ["Interrupt controller instead of UART polling", "Write buffer: no freeze on stores",
                         "Register xbar select → 150–200 MHz"]),
        ("Tape-out", ["SDF-annotated GLS, fix slew / fanout at ss", "Caravel harness + I/O pads, DFT scan",
                      "IR-drop analysis, on-chip DAC + comparator"]),
        ("Verification", ["UVM constrained-random AXI / APB", "Functional coverage closure",
                          "Formal properties for VALID/READY"])]
for i, (h, items) in enumerate(cols):
    x = 0.6 + i * 4.15
    box(s, x, 1.65, 3.95, 3.6, fill=LIGHT)
    badge(s, x + 0.3, 1.9, str(i + 1), d=0.6)
    text(s, x + 1.05, 1.95, 2.8, 0.55, h, size=21, font=HEAD, bold=True, color=NAVY)
    text(s, x + 0.3, 2.85, 3.45, 3.5, ["• " + t for t in items], size=16, spacing=12)

# =========================================================== 18 thank you
s = slide(None, dark=True, notes="Thank you. I am happy to take questions, and I can open any waveform in GTKWave or the layout in KLayout live.")
text(s, 0.8, 2.3, 7.5, 1.2, "Thank you", size=54, font=HEAD, bold=True, color=WHITE)
text(s, 0.8, 3.6, 7.5, 0.6, "Questions & live demo: GTKWave · KLayout · schematic", size=20, color=ICE)
text(s, 0.8, 4.6, 7.5, 0.9, [[("Lê Kỳ Dũng  ·  SE190745", {"bold": True, "color": COPPER, "size": 18})]])
pic(s, F + "/layout_zoom.png", 8.6, 1.4, 4.1, 4.6, border=False)

prs.save(sys.argv[1])
print("saved", sys.argv[1], "slides", n_slide[0])
