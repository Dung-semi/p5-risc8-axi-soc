"""make_gtkw_all.py - one GTKWave save file with every signal group (CPU, AXI, APB, timer, ADC, UART, GPIO)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_gtkw import widths
proj = os.path.abspath(sys.argv[1]); vcd = os.path.join(proj, "sim", "tb_soc.vcd"); w = widths(vcd)
D = "tb_soc.dut."
groups = [
 ("Clock / reset", [("tb_soc.clk", "b"), ("tb_soc.rst_n", "b")]),
 ("CPU pipeline", [(D+"u_cpu.pc", "h"), (D+"u_cpu.fd_instr", "h"), (D+"u_cpu.de_op", "h"), (D+"u_cpu.em_op", "h"),
                   (D+"u_cpu.stall_id", "b"), (D+"u_cpu.ex_take", "b"), (D+"u_cpu.freeze", "b"), (D+"u_cpu.retire", "b")]),
 ("AXI4-Lite write", [(D+"awaddr", "h"), (D+"awvalid", "b"), (D+"awready", "b"), (D+"wdata", "h"), (D+"wstrb", "h"),
                      (D+"wvalid", "b"), (D+"wready", "b"), (D+"bvalid", "b"), (D+"bready", "b"), (D+"bresp", "h")]),
 ("AXI4-Lite read", [(D+"araddr", "h"), (D+"arvalid", "b"), (D+"arready", "b"), (D+"rvalid", "b"), (D+"rready", "b"),
                     (D+"rdata", "h"), (D+"rresp", "h")]),
 ("APB (UART)", [(D+"paddr", "h"), (D+"pwrite", "b"), (D+"pwdata", "h"), (D+"psel_uart", "b"), (D+"penable", "b"), (D+"pready_uart", "b")]),
 ("Timer", [(D+"u_timer.u_timer.cnt", "a"), ("tb_soc.pwm_out", "b"), ("tb_soc.cap_in", "b"), ("tb_soc.timer_irq", "b")]),
 ("SAR ADC", [("tb_soc.adc_sample", "b"), ("tb_soc.adc_dac", "d"), ("tb_soc.adc_cmp", "b"), (D+"u_adc.u_sar.done", "b"), (D+"u_adc.u_sar.result", "d")]),
 ("UART pins / GPIO", [("tb_soc.uart_rx", "b"), ("tb_soc.uart_tx", "b"), ("tb_soc.gpio_out", "h")]),
]
flag = {"b": "@28", "h": "@22", "d": "@24", "a": "@8024"}
L = [f'[dumpfile] "{vcd}"', "[timestart] 150000", "[size] 1800 950", "[pos] 0 0",
     "*-8.0 150000 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1",
     "[treeopen] tb_soc.", "[treeopen] tb_soc.dut.", "[sst_width] 220", "[signals_width] 230"]
missing = []
for name, sigs in groups:
    L += ["@200", f"-{name}"]
    for p, k in sigs:
        if p not in w: missing.append(p); continue
        L += [flag[k], p + w[p]]
        if k == "a": L += ["@20000", "-"] * 4
open(os.path.join(proj, "gtkw", "all_signals.gtkw"), "w").write("\n".join(L) + "\n")
open(os.path.join(proj, "gtkw", "all_signals.tcl"), "w").write("gtkwave::setZoomRangeTimes 150000 380000\n")
print("missing:", missing)
