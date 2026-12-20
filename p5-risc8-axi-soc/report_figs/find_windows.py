"""find_windows.py - find time windows in the RTL VCD for the extra waveform figures."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_waves import load_vcd, val_at, to_int
vcd = sys.argv[1]
names = []
for line in open(vcd):
    t = line.split()
    if line.startswith("$enddefinitions"): break
    if t and t[0] == "$scope": names.append(t[2])
D = "tb_soc.dut."
want = ["tb_soc.uart_tx", "tb_soc.uart_rx", D+"psel_uart", D+"pwrite", D+"penable", D+"paddr", D+"prdata_uart",
        "tb_soc.pwm_out", D+"u_timer.u_timer.cnt"]
d = load_vcd(vcd, want)
def edges(ch, v): return [t for t, x in ch if x == v]
tx = edges(d["tb_soc.uart_tx"], "0"); rx = edges(d["tb_soc.uart_rx"], "0")
print("uart_tx first falls:", tx[:3], " count", len(tx))
print("uart_rx first falls:", rx[:3], " count", len(rx))
ps = d[D+"psel_uart"]; pw = d[D+"pwrite"]; pa = d[D+"paddr"]
rd = [t for t, v in ps if v == "1" and val_at(pw, t) == "0"]
print("APB reads (psel & !pwrite):", [(t, hex(to_int(val_at(pa, t)) or 0)) for t in rd[:6]])
pr = d[D+"prdata_uart"]; print("prdata_uart changes:", pr[:6])
pwm = d["tb_soc.pwm_out"]; r = edges(pwm, "1"); f = edges(pwm, "0")
print("pwm rises:", r[:8]); print("pwm falls:", f[:8])
