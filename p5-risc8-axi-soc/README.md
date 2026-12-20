# P5 Capstone: RISC8 5-stage pipeline + AMBA AXI4-Lite / APB SoC, RTL → GDSII (Sky130)

The P4 RISC8 grows into a small SoC: a 5-stage pipelined CPU (forwarding, load-use stall, branch flush,
bus freeze) talks over AXI4-Lite to a 16-byte RAM, the P3 timer and a SAR-ADC controller; an AXI→APB
bridge serves the P4 UART and a GPIO port. Built from the course lab manual (Parts B–O); Parts P–R
(signoff, 200 MHz experiment, final check) were added here.

![block diagram](report_figs/soc_block_diagram.png)

## Results

| Check | Result |
|---|---|
| RTL simulation | TEST PASSED, 1,956 instructions / 6,075 clocks, CPI 3.10, 0 AXI/APB protocol errors |
| Experiments | NO_FORWARDING 4.03, APB_WAIT 3.60, AXI_WAIT 3.20, both 3.73: all PASS |
| Synthesis (Yosys 0.62) | 3,347 Sky130 cells, 35,974 µm², 765 flip-flops |
| Pre-layout STA, 100 MHz | setup +2.61 ns, hold +0.11 ns |
| LEC | 781 / 781 proven |
| GLS | synthesis netlist and routed netlist: TEST PASSED (868 clk/bit) |
| Layout 100 MHz (`config_ssfix.json`) | die 301 × 312 µm; all 9 corners clean: tt setup +4.93 / hold +0.32, ss setup +0.64; skew 0.052 ns; 0 DRC / LVS / antenna |
| 200 MHz (Part Q) | tt passes, ss setup −2.86 ns: fails as intended |
| `make final` | P5 FINAL CHECK: ALL PASS |

Details, differences from the manual and the reasons: `report_figs/P5_SUMMARY.md`. Evidence index: `report_figs/INDEX.md`.

## Folders
```
src/          20 RTL files (alu, regfile, uart_tx, uart_rx reused from P4)
tb/           tb_soc.v (self-checking), amba_checker.v (AXI4-Lite + APB rule monitor)
constraints/  risc8_soc.sdc (100 MHz), risc8_soc_200mhz.sdc (Part Q)
scripts/      run_sim, run_experiments, run_synth, run_sta + sta.tcl, run_lec, run_gls,
              signoff_summary.cpp, final_check.sh
config.json         layout as in the manual, FP_CORE_UTIL 50 (60 congests the router)
config_ssfix.json   config.json + multi-corner timing repair: the final layout
config_200mhz.json  Part Q experiment
report_figs/  evidence: logs, metrics, waveforms (Part J/K), layout images, summary
```

## Commands
```bash
make sim            # RTL simulation (Ubuntu)
make experiments    # Part K table
make waves          # waveform pictures from sim/tb_soc.vcd
# tool shell (librelane --dockerized), or TS=<wrapper> from Ubuntu:
make synth sta lec gls gls_routed
# layout from Ubuntu (Docker running):
make flow_ssfix     # final 100 MHz layout
make flow_200       # Part Q, 200 MHz WITH error
make summary        # signoff at tt and ss
make final          # Part R: one PASS/FAIL line per check
gtkwave sim/tb_soc.vcd &
klayout -l ~/.ciel/ciel/sky130/versions/*/sky130A/libs.tech/klayout/tech/sky130A.lyp runs/run_100mhz_ssfix/final/gds/risc8_soc_top.gds &
```
