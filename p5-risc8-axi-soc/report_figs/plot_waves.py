"""plot_waves.py - draw GTKWave-style waveform pictures from the RTL VCD (Part J / K).

usage: python plot_waves.py <vcd> <out_dir> [axi_wait_vcd]
Each figure: a list of signals and a time window (ns). 1-bit signals are drawn as
steps, buses as hex value boxes, signals marked 'analog' as a step plot.
"""
import sys, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load_vcd(path, wanted):
    ids, scope, scale = {}, [], 1.0
    data = {w: [] for w in wanted}
    with open(path) as f:
        it = iter(f)
        for line in it:
            t = line.split()
            if not t:
                continue
            if t[0] == "$timescale":
                s = " ".join(t[1:]) if len(t) > 1 else next(it).strip()
                m = re.match(r"(\d+)\s*(fs|ps|ns|us)", s)
                scale = int(m.group(1)) * {"fs": 1e-6, "ps": 1e-3, "ns": 1.0, "us": 1e3}[m.group(2)]
            elif t[0] == "$scope":
                scope.append(t[2])
            elif t[0] == "$upscope":
                scope.pop()
            elif t[0] == "$var":
                p = ".".join(scope + [t[4]])
                if p in data:
                    ids.setdefault(t[3], []).append(p)
            elif t[0] == "$enddefinitions":
                break
        now = 0.0
        for line in it:
            c = line[0] if line else ""
            if c == "#":
                now = int(line[1:]) * scale
            elif c in "01xzXZ":
                k = line[1:].strip()
                for p in ids.get(k, ()):
                    data[p].append((now, line[0]))
            elif c in "bB":
                v, k = line[1:].split()
                for p in ids.get(k, ()):
                    data[p].append((now, v))
    missing = [w for w in wanted if not data[w]]
    if missing:
        print("WARNING no data for:", missing)
    return data


def val_at(ch, t):
    v = None
    for tt, x in ch:
        if tt > t:
            break
        v = x
    return v


def to_int(v):
    try:
        return int(v, 2)
    except (TypeError, ValueError):
        return None


def draw(data, sigs, t0, t1, title, out, marks=()):
    n = len(sigs)
    heights = [2.2 if s[2] == "analog" else 1.0 for s in sigs]
    fig, axes = plt.subplots(n, 1, figsize=(13, 0.55 * sum(heights) + 1.2), sharex=True,
                             gridspec_kw={"height_ratios": heights})
    if n == 1:
        axes = [axes]
    for ax, (path, label, kind) in zip(axes, sigs):
        ch = data.get(path, [])
        pts = [(t0, val_at(ch, t0))] + [(t, v) for t, v in ch if t0 < t < t1] + [(t1, None)]
        ax.set_yticks([])
        ax.set_ylabel(label, rotation=0, ha="right", va="center", fontsize=9)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        if kind == "bit":
            xs, ys = [], []
            for (ta, va), (tb, _) in zip(pts, pts[1:]):
                y = 1 if va == "1" else 0 if va == "0" else 0.5
                xs += [ta, tb]; ys += [y, y]
            ax.plot(xs, ys, color="#1a7f37", lw=1.4, drawstyle="default")
            ax.set_ylim(-0.3, 1.3)
        elif kind == "analog":
            xs, ys = [], []
            for (ta, va), (tb, _) in zip(pts, pts[1:]):
                y = to_int(va)
                if y is None:
                    continue
                xs += [ta, tb]; ys += [y, y]
            ax.plot(xs, ys, color="#0550ae", lw=1.3)
            if ys:
                ax.set_ylim(min(ys) - 5, max(ys) + 5)
                ax.set_yticks([min(ys), max(ys)])
                ax.tick_params(axis="y", labelsize=7)
        else:  # bus
            for (ta, va), (tb, _) in zip(pts, pts[1:]):
                iv = to_int(va)
                ax.fill_between([ta, tb], 0.15, 0.85, color="#ddf4ff", ec="#0550ae", lw=0.8)
                if iv is not None and (tb - ta) > (t1 - t0) * 0.03:
                    txt = (f"{iv}" if kind == "dec" else f"{iv:X}")
                    ax.text((ta + tb) / 2, 0.5, txt, ha="center", va="center", fontsize=7)
            ax.set_ylim(0, 1)
        for m in marks:
            ax.axvline(m, color="#cf222e", lw=0.8, ls="--")
    axes[-1].set_xlabel("time (ns)")
    axes[-1].set_xlim(t0, t1)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    print("saved", out)


D = "tb_soc.dut."
FIGS = [
    ("J19_axi_write.png", "Part J-19: AXI4-Lite write (CPU sets the timer)", 5520, 5700,
     [("tb_soc.clk", "clk", "bit"), (D + "awaddr", "awaddr", "bus"), (D + "awvalid", "awvalid", "bit"),
      (D + "awready", "awready", "bit"), (D + "wdata", "wdata", "bus"), (D + "wstrb", "wstrb", "bus"),
      (D + "wvalid", "wvalid", "bit"), (D + "wready", "wready", "bit"), (D + "bvalid", "bvalid", "bit"),
      (D + "bready", "bready", "bit"), (D + "bresp", "bresp", "bus")]),
    ("J20_axi_read.png", "Part J-20: AXI4-Lite read of ADC_DATA (0x10)", 11110, 11260,
     [("tb_soc.clk", "clk", "bit"), (D + "araddr", "araddr", "bus"), (D + "arvalid", "arvalid", "bit"),
      (D + "arready", "arready", "bit"), (D + "rvalid", "rvalid", "bit"), (D + "rready", "rready", "bit"),
      (D + "rdata", "rdata", "bus"), (D + "rresp", "rresp", "bus")]),
    ("J21_apb_write.png", "Part J-21: AXI write to 0xF0 -> bridge -> APB write to the UART", 240, 330,
     [("tb_soc.clk", "clk", "bit"), (D + "awaddr", "awaddr", "bus"), (D + "awvalid", "awvalid", "bit"),
      (D + "awready", "awready", "bit"), (D + "bvalid", "bvalid", "bit"), (D + "paddr", "paddr", "bus"),
      (D + "pwrite", "pwrite", "bit"), (D + "pwdata", "pwdata", "bus"), (D + "psel_uart", "psel_uart", "bit"),
      (D + "penable", "penable", "bit"), (D + "pready_uart", "pready_uart", "bit")]),
    ("J22_pipeline.png", "Part J-22: inside the pipeline - freeze, load-use stall, branch flush, retire", 150, 380,
     [("tb_soc.clk", "clk", "bit"), (D + "u_cpu.pc", "pc", "bus"), (D + "u_cpu.fd_instr", "fd_instr", "bus"),
      (D + "u_cpu.de_op", "de_op", "bus"), (D + "u_cpu.em_op", "em_op", "bus"),
      (D + "u_cpu.stall_id", "stall_id", "bit"), (D + "u_cpu.ex_take", "ex_take", "bit"),
      (D + "u_cpu.freeze", "freeze", "bit"), (D + "u_cpu.retire", "retire", "bit")]),
    ("J23_timer.png", "Part J-23: timer counter sawtooth, PWM 25 %, capture -> IRQ", 25800, 32000,
     [(D + "u_timer.u_timer.cnt", "cnt", "analog"), ("tb_soc.pwm_out", "pwm_out", "bit"),
      ("tb_soc.cap_in", "cap_in", "bit"), ("tb_soc.timer_irq", "timer_irq", "bit")]),
    ("J24_adc.png", "Part J-24: one SAR ADC conversion (binary search -> 160)", 455, 855,
     [("tb_soc.clk", "clk", "bit"), ("tb_soc.adc_sample", "adc_sample", "bit"), ("tb_soc.adc_dac", "adc_dac", "dec"),
      ("tb_soc.adc_cmp", "adc_cmp", "bit"), (D + "u_adc.u_sar.done", "done", "bit"),
      (D + "u_adc.u_sar.result", "result", "dec")]),
    # extra figures for the report / presentation (APB read, UART TX, UART RX, PWM alone)
    ("J25_apb_read.png", "APB read: CPU polls UART STATUS (0xF4) through the bridge", 300, 420,
     [("tb_soc.clk", "clk", "bit"), (D + "araddr", "araddr", "bus"), (D + "arvalid", "arvalid", "bit"),
      (D + "arready", "arready", "bit"), (D + "paddr", "paddr", "bus"), (D + "pwrite", "pwrite", "bit"),
      (D + "psel_uart", "psel_uart", "bit"), (D + "penable", "penable", "bit"), (D + "pready_uart", "pready_uart", "bit"),
      (D + "prdata_uart", "prdata_uart", "bus"), (D + "rvalid", "rvalid", "bit"), (D + "rdata", "rdata", "bus")]),
    ("J26_uart_tx.png", "UART TX: one frame 'O' (0x4F) = start + 8 data (LSB first) + stop", 230, 1980,
     [("tb_soc.clk", "clk", "bit"), (D + "paddr", "paddr", "bus"), (D + "pwrite", "pwrite", "bit"),
      (D + "pwdata", "pwdata", "bus"), (D + "psel_uart", "psel_uart", "bit"), (D + "u_uart.tx_busy", "tx_busy", "bit"),
      ("tb_soc.uart_tx", "uart_tx", "bit")]),
    ("J27_uart_rx.png", "UART RX: testbench sends one byte, rx_valid, CPU reads it over APB", 31400, 33600,
     [("tb_soc.uart_rx", "uart_rx", "bit"), (D + "u_uart.rx_valid", "rx_valid", "bit"), (D + "u_uart.rx_byte", "rx_byte", "bus"),
      (D + "paddr", "paddr", "bus"), (D + "psel_uart", "psel_uart", "bit"), (D + "prdata_uart", "prdata_uart", "bus")]),
    ("J28_pwm.png", "PWM: duty changes from 25 % to 50 % after the CPU writes the compare register", 30000, 47500,
     [(D + "u_timer.u_timer.cnt", "cnt", "analog"), ("tb_soc.pwm_out", "pwm_out", "bit"),
      (D + "awaddr", "awaddr", "bus"), (D + "awvalid", "awvalid", "bit"), (D + "wdata", "wdata", "bus")]),
]

if __name__ == "__main__":
    vcd, out = sys.argv[1], sys.argv[2]
    wanted = sorted({s[0] for f in FIGS for s in f[4]})
    data = load_vcd(vcd, wanted)
    for name, title, t0, t1, sigs in FIGS:
        draw(data, sigs, t0, t1, title, os.path.join(out, name))
    if len(sys.argv) > 3:   # Experiment 2: AXI_WAIT, first timer read (araddr 0x30..0x3A)
        sigs = FIGS[1][4]
        d2 = load_vcd(sys.argv[3], [s[0] for s in sigs])
        av, aa = d2[D + "arvalid"], d2[D + "araddr"]
        t_start = next(t for t, v in av if v == "1" and 0x30 <= (to_int(val_at(aa, t)) or 0) <= 0x3A)
        draw(d2, sigs, t_start - 30, t_start + 120,
             "Part K-26: AXI_WAIT ON - timer read, ARVALID held until ARREADY", os.path.join(out, "K26_axi_wait.png"))
