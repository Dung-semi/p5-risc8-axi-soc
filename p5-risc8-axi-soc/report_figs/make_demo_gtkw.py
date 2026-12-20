"""One GTKWave save file, signals grouped by bus/peripheral (for live demo)."""
import os
P = os.path.expanduser("~/p5-risc8-axi-soc")
D = "tb_soc.dut."
def b(s): return ("@28", s)       # 1-bit, binary
def h(s): return ("@22", s)       # bus, hex
G = [
 ("1. AXI4-Lite WRITE (AW / W / B)", [h(D+"awaddr[31:0]"), b(D+"awvalid"), b(D+"awready"),
   h(D+"wdata[31:0]"), h(D+"wstrb[3:0]"), b(D+"wvalid"), b(D+"wready"),
   b(D+"bvalid"), b(D+"bready"), h(D+"bresp[1:0]")]),
 ("2. AXI4-Lite READ (AR / R)", [h(D+"araddr[31:0]"), b(D+"arvalid"), b(D+"arready"),
   b(D+"rvalid"), b(D+"rready"), h(D+"rdata[31:0]"), h(D+"rresp[1:0]")]),
 ("3. APB WRITE / READ (SETUP -> ACCESS)", [h(D+"paddr[31:0]"), b(D+"pwrite"), b(D+"psel_uart"),
   b(D+"penable"), b(D+"pready_uart"), h(D+"pwdata[31:0]"), h(D+"prdata_uart[31:0]")]),
 ("4. UART TX", [b(D+"u_uart.tx_busy"), b("tb_soc.uart_tx")]),
 ("5. UART RX", [b("tb_soc.uart_rx"), b(D+"u_uart.rx_valid"), h(D+"u_uart.rx_byte[7:0]")]),
 ("6. TIMER / PWM", [("@8024", D+"u_timer.u_timer.cnt[15:0]")] + [("@20000", "-")]*5 +
   [b("tb_soc.pwm_out"), b("tb_soc.cap_in"), b("tb_soc.timer_irq")]),
 ("7. SAR ADC", [b("tb_soc.adc_sample"), h("tb_soc.adc_dac[7:0]"), b("tb_soc.adc_cmp"),
   b(D+"u_adc.u_sar.done"), h(D+"u_adc.u_sar.result[7:0]")]),
 ("8. RISC8 PIPELINE", [h(D+"u_cpu.pc[7:0]"), h(D+"u_cpu.fd_instr[15:0]"), h(D+"u_cpu.de_op[3:0]"),
   h(D+"u_cpu.em_op[3:0]"), b(D+"u_cpu.stall_id"), b(D+"u_cpu.ex_take"),
   b(D+"u_cpu.freeze"), b(D+"u_cpu.retire")]),
]
L = ['[*] P5 RISC8 AXI SoC - demo (all buses, grouped)',
     f'[dumpfile] "{P}/sim/tb_soc.vcd"', '[timestart] 0', '[size] 1900 1000', '[pos] 0 0',
     '[treeopen] tb_soc.', '[treeopen] tb_soc.dut.', '[sst_width] 220', '[signals_width] 300',
     '[sst_expanded] 0', '@28', 'tb_soc.clk', '@28', 'tb_soc.rst_n']
for name, sigs in G:
    L += ["@800200", "-" + name]
    for f, s in sigs: L += [f, s]
    L += ["@1000200", "-" + name]
open(f"{P}/gtkw/P5_demo.gtkw", "w").write("\n".join(L) + "\n")
print("ok")
