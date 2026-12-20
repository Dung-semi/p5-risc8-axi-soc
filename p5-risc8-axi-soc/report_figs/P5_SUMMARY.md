# P5 Capstone: RISC8 5-stage + AMBA AXI4-Lite/APB SoC, RTL → GDSII (Sky130)

Project: `~/p5-risc8-axi-soc` (WSL Ubuntu 24.04). Tools: Icarus 12 (host), LibreLane 3.0.17 container (Yosys 0.62, OpenSTA, OpenROAD 2026-02), Sky130A hd.
Code: built from the lab manual Parts B–O (4 files reused from P4: alu, regfile, uart_tx, uart_rx).
The manual's Parts P, Q, R were not in the zip; they were done the P4 way (signoff_summary, a 200 MHz run, this summary).

## Results vs the manual

| Part | Check | Mine | Manual | Match |
|---|---|---|---|---|
| H | Compile 20 RTL files, `-Wall` | exit 0, no warnings | 20 files, no warnings | ✔ |
| I | RTL sim | TEST PASSED; 1,956 instr / 6,075 clk, CPI 3.10; 592 stalls; 0 protocol errors | same | ✔ exact |
| K | Experiments (CPI) | 3.10 / 4.03 / 3.60 / 3.20 / 3.73, all PASSED | 3.10 / 4.03 / 3.60 / 3.20 / 3.73 | ✔ exact |
| L | Synthesis | 3,347 cells, 35,974.5 µm², 765 FF, 0 problems | 3,369 cells, 35,608 µm² (LibreLane screenshot in the zip: 3,347 / 35,974.5) | ✔ (version) |
| M | Pre-layout STA, 100 MHz tt | setup +2.606 ns, hold +0.114 ns, MET | +4.01 / +0.11 | setup lower, see note 1 |
| M | Worst hold path | `u_adc.u_sar.cmp_sync[0] → cmp_s` | cmp_sync[0] → cmp_s | ✔ |
| N | LEC | 781 / 781 proven | 781 proven | ✔ exact |
| N | GLS (868 clk/bit, 2.8 ms) | TEST PASSED | TEST PASSED | ✔ |
| O | Layout 100 MHz | Flow complete (after FP_CORE_UTIL 60 → 50, note 2); die 301.1 × 311.8 µm | ~275 × 286 µm | ✔ (bigger die) |
| P | Signoff tt @100 MHz | setup +4.281, hold +0.316 (worst-of-tt), skew 0.046 ns, 0 DRC / 0 LVS / 0 antenna: ALL TARGETS MET | every corner PASS | tt ✔ |
| P | Signoff ss @100 MHz | setup **−0.565 ns** (TNS −9.4, 62 endpoints), hold +0.846 | expected PASS | ✘ note 3 |
| P | **Final: 100 MHz with `config_ssfix.json`** | **every one of the 9 corners passes**: tt setup +4.929 / hold +0.317, ss setup +0.639 / hold +0.871, ff hold +0.108; 0 setup / 0 hold violations; skew 0.052 ns; 0 DRC / 0 LVS / 0 antenna; ALL TARGETS MET at tt and at ss | every corner PASS | ✔ |
| extra | GLS on the final routed netlist | TEST PASSED (same 5 UART lines, PWM, IRQ, GPIO) | not in manual | ✔ |
| R | `make final` (scripts/final_check.sh) | 12 checks, P5 FINAL CHECK: ALL PASS | not in zip | ✔ |
| Q | 200 MHz, tt | setup +0.259, hold +0.308: tt still passes | n/a | n/a |
| Q | 200 MHz, ss (WITH error) | setup **−2.855 ns**, TNS −1005, 2,408 setup violations | slow-corner setup negative, FAIL | ✔ as intended |

Other layout numbers @100 MHz: 14,290 instances (5,290 std cells; the rest are fill/tap/decap), core 83,555 µm², utilization 0.644, route length 128,181 µm, power (tt) 6.5 mW; at 200 MHz power doubles (13.0 mW).
Design-rule counts from metrics.json (all corners, 100 MHz): max fanout 34, max slew 9, max cap 1 (slew/cap only at ss). Lint warnings: 464 (unused bus bits, as the manual says).

## Notes
1. **Pre-layout setup +2.61 vs +4.01 ns.** Same tool family but the netlist differs (Yosys 0.62 maps a few cells differently). Both worst paths are of the same kind: one unbuffered high-fanout gate (mine: `a211oi_1` driving 100 inputs, 4.91 ns; manual: `nor4_1` driving ~65, 4.44 ns) from the interconnect's address/select register. Layout buffers such nets: post-route tt setup is +4.28 ns.
2. **FP_CORE_UTIL 60 → 50 (the only change to the manual's files).** With 60, global routing stopped with congestion (overflow 144, mostly met2; `O_util60_congestion.txt`). The original config is saved as `logs/config_manual_util60.json`; the failed run is kept as `runs/run_100mhz_util60_failed`. `config_200mhz.json` uses 50 as well.
3. **ss corner at 100 MHz fails by 0.565 ns.** Worst path (`O_ss_worst_setup_path.txt`): `u_cpu.fd_instr[15]` (ID decode) → hazard/stall logic → two fanout buffers that OpenROAD built from slow delay cells (`clkdlybuf4s25_1`, `dlymetal6s2s_1`) → ID/EX register. Arrival 11.24 ns in a 10 ns period. At ss the chip would run at about 1 / 10.6 ns ≈ 95 MHz. LibreLane signs off at tt by default, which passes with +4.28 ns.
   **Fixed** (run `runs/run_100mhz_ssfix`, file `config_ssfix.json` = `config.json` + 3 keys; RTL and SDC unchanged): the cause was `RSZ_CORNERS = null`, so the resizer repaired timing only at the default corner (nom_tt) and never saw ss. Added
   `"RSZ_CORNERS": ["nom_tt_025C_1v80","nom_ss_100C_1v60","max_ss_100C_1v60","nom_ff_n40C_1v95","min_ff_n40C_1v95"]`, `"PL_TIMING_DRIVEN": true`, `"RUN_POST_GRT_RESIZER_TIMING": true`.
   Result: ss setup −0.565 → +0.639 ns, tt setup +4.28 → +4.93 ns, all 9 corners clean, same die, 5,255 std cells, power 6.4 mW. Remaining design-rule counts (not timing): max fanout 37 (all corners), max slew 9–10 and max cap 1–2 at ss only. The layout images (`layout_*.png`, `or_*.png`) are from this final run.
4. **200 MHz** additionally needs `CLKS_PER_BIT` changed for the right baud rate; the run here is only the timing experiment of Part Q.
5. Signoff is at the typical corners (LibreLane default). `signoff_summary` (from P4) prints "P4 SIGNOFF" in its last line; it is the same checker.
