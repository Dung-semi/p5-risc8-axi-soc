"""make_gtkw.py - write one GTKWave save file (.gtkw) per Part J/K figure.

usage: python make_gtkw.py <proj_dir>
Each file opens the VCD with the signals of that figure already added and the
time window of the figure already zoomed in: gtkwave gtkw/J19_axi_write.gtkw
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_waves import FIGS, load_vcd, val_at, to_int, D

proj = os.path.abspath(sys.argv[1])
out = os.path.join(proj, "gtkw")
os.makedirs(out, exist_ok=True)


def widths(vcd):
    w, scope = {}, []
    for line in open(vcd):
        t = line.split()
        if not t:
            continue
        if t[0] == "$scope":
            scope.append(t[2])
        elif t[0] == "$upscope":
            scope.pop()
        elif t[0] == "$var":
            p = ".".join(scope + [t[4]])
            n = int(t[2])
            rng = t[5] if len(t) > 6 and t[5].startswith("[") else (f"[{n-1}:0]" if n > 1 else "")
            w[p] = rng
        elif t[0] == "$enddefinitions":
            break
    return w


def write(name, title, vcd, t0, t1, sigs):
    w = widths(vcd)
    ps0, ps1 = int(t0 * 1000), int(t1 * 1000)          # VCD timescale is 1 ps
    wave_px = 1400                                       # wave area of a 1800 px wide window
    zoom = -math.log2((ps1 - ps0) / wave_px)
    lines = [f"[*] {title}",
             f'[dumpfile] "{vcd}"',
             f"[timestart] {ps0}",
             "[size] 1800 950",
             "[pos] 0 0",
             f"*{zoom:.6f} {ps0} -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1",
             "[treeopen] tb_soc.", "[treeopen] tb_soc.dut.",
             "[sst_width] 220", "[signals_width] 200", "[sst_expanded] 1", "[sst_vpaned_height] 300"]
    for path, label, kind in sigs:
        # flags: 0x20 right-justify, 0x2 hex, 0x4 dec, 0x8 bin, 0x8000 analog step
        flag = {"bit": "@28", "dec": "@24", "analog": "@8024"}.get(kind, "@22")
        lines += [flag, path + w.get(path, "")]
        if kind == "analog":                  # 0x20000 blank rows = taller analog trace
            lines += ["@20000", "-"] * 6
    path = os.path.join(out, name.replace(".png", ".gtkw"))
    open(path, "w").write("\n".join(lines) + "\n")
    # Tcl run after loading: set the exact time window of the figure
    tcl = [f"gtkwave::setZoomRangeTimes {ps0} {ps1}"]
    open(path.replace(".gtkw", ".tcl"), "w").write("\n".join(tcl) + "\n")
    print("wrote", path)


vcd = os.path.join(proj, "sim", "tb_soc.vcd")
for name, title, t0, t1, sigs in FIGS:
    write(name, title, vcd, t0, t1, sigs)

vcd2 = os.path.join(proj, "sim", "axiwait", "tb_soc.vcd")
if os.path.exists(vcd2):
    sigs = FIGS[1][4]
    d2 = load_vcd(vcd2, [D + "arvalid", D + "araddr"])
    av, aa = d2[D + "arvalid"], d2[D + "araddr"]
    ts = next(t for t, v in av if v == "1" and 0x30 <= (to_int(val_at(aa, t)) or 0) <= 0x3A)
    write("K26_axi_wait.png", "Part K-26: AXI_WAIT ON, timer read", vcd2, ts - 30, ts + 120, sigs)
