# P5 report_figs: evidence index

All files come from runs on this machine. See P5_SUMMARY.md for the comparison table and notes.

| File | What it proves |
|---|---|
| P5_SUMMARY.md | Results vs manual, every difference explained |
| H_compile_all.txt | 20 RTL files compile with `-Wall`, exit 0 |
| I_rtl_sim.txt | RTL sim: OK, 625mV, PWM 25 %→50 %, capture IRQ, 296mV; 0 AXI/APB protocol errors; CPI 3.10; TEST PASSED |
| K_experiments.txt | Experiments 1 + 2: NO_FORWARDING / APB_WAIT / AXI_WAIT, all PASSED, CPI table |
| L_synth_stat.txt, L_synth_summary.txt | 3,347 Sky130 cells, 35,974.5 µm², 765 flip-flops |
| M_sta_summary.txt | Pre-layout STA @100 MHz: setup +2.606, hold +0.114, TIMING MET |
| M_worst_setup_path.txt | Worst setup path (unbuffered fanout-100 gate) |
| M_worst_hold_path.txt | Worst hold path: ADC comparator synchronizer cmp_sync[0] → cmp_s |
| N_lec.txt | LEC 781/781 proven |
| N_gls.txt | Gate-level sim at 868 clk/bit (2.8 ms chip time): TEST PASSED |
| N_gls_routed_netlist.txt | Extra: the same testbench on the final routed netlist (run_100mhz_ssfix): TEST PASSED |
| R_make_sim.txt | `make sim` output: CPI 3.10, TEST PASSED |
| O_hold_repair_cells.txt | Final netlist: 589 hold buffers (dlygate4sd3_1), 112 clkdlybuf4s25_1, 94 clock-tree buffers |
| R_final_check.txt | Part R (`make final`): 12 checks, P5 FINAL CHECK: ALL PASS |
| G_sdc.txt | Both SDC files (100 MHz and the Part Q 200 MHz one) |
| L_synth_check.txt | Yosys `check` passes: 0 problems (3 times in the flow) |
| O_flow_warnings.txt | Every LibreLane warning type in the final run, with count and why it is harmless; 0 ERROR |
| schem_top.png / .svg / .dot | Yosys schematic of the whole chip risc8_soc_top: every sub-module as a box with all wires (open interactively: `xdot report_figs/schem_top.dot`) |
| schem_adc_sar.png / .svg / .dot | Yosys RTL schematic of the SAR ADC controller (state, bit_n, one_hot, dac, result) |
| schem_axil2apb.png / .svg / .dot | Yosys RTL schematic of the AXI4-Lite → APB bridge |
| soc_block_diagram.png / .svg / .dot | Block diagram of the SoC with the memory map |
| gtkwave/J19_axi_write.png … J24_adc.png | **Part J: real GTKWave screenshots** (opened with gtkw/<name>.gtkw, zoom set by gtkw/<name>.tcl) |
| gtkwave/K26_axi_wait.png | Part K experiment 2 (real GTKWave): AXI_WAIT on, ARVALID held until ARREADY |
| script_drawn_waves/ | Older matplotlib drawings of the same windows (plot_waves.py); use the gtkwave/ ones in the report |
| O_util60_congestion.txt | Why FP_CORE_UTIL was lowered: routing congestion at 60 % |
| O_signoff_100mhz_tt.txt | Signoff @100 MHz, tt: ALL TARGETS MET (0 DRC/LVS/antenna) |
| O_signoff_100mhz_ss.txt | Same run judged at ss: setup −0.565 ns |
| O_ss_worst_setup_path.txt | The failing ss path (ID decode → stall logic → ID/EX) |
| O_metrics_100mhz.json | All LibreLane metrics, 100 MHz |
| P_config_ssfix.json | Final layout config: config.json + multi-corner resizer (RSZ_CORNERS), timing-driven placement, post-GRT timing repair |
| P_signoff_100mhz_ssfix_tt.txt | **Final** signoff @100 MHz, tt: ALL TARGETS MET (setup +4.929, hold +0.317) |
| P_signoff_100mhz_ssfix_ss.txt | **Final** signoff @100 MHz judged at ss: setup +0.639, hold +0.871, PASS |
| P_metrics_100mhz_ssfix.json | All metrics of the final run (9 corners, 0 setup/hold violations) |
| Q_signoff_200mhz_tt.txt / _ss.txt | Part Q: 200 MHz passes tt (+0.259) but fails ss (−2.855, TNS −1005) |
| Q_metrics_200mhz.json | All LibreLane metrics, 200 MHz |
| (images below) | All layout images are from the final run `runs/run_100mhz_ssfix` |
| layout_full.png | Whole chip from the final GDS (KLayout batch, klayout_snap.py) |
| layout_zoom.png | 25 × 25 µm zoom (140–165 µm): cells, wires, vias |
| or_floorplan.png | Floorplan after tap/endcap: die, core, rows of taps, pins |
| or_pdn.png | Power grid |
| or_placement.png | After global placement |
| or_cts.png | After CTS: clock nets highlighted |
| or_routing.png | After detailed routing |
| or_*.tcl | OpenROAD scripts that made the images |

## Real GTKWave screenshots: ready-made save files
`report_figs/make_gtkw.py` wrote `gtkw/<figure>.gtkw` (signals + time window of each J/K figure). Take each shot with:
`cd ~/p5-risc8-axi-soc && gtkwave gtkw/J19_axi_write.gtkw &` (same for J20…J24, K26), then Win+Shift+S.
If the window is not exactly at the right zoom, use the zoom buttons (or Ctrl+scroll). For J23, right-click `cnt` → Data Format → Analog → Step.

## Real GTKWave screenshots by hand (older notes)
The J/K pictures above are drawn by script from the same VCD. If your teacher wants real GTKWave windows, take them with these settings.
Open: `cd ~/p5-risc8-axi-soc && gtkwave sim/tb_soc.vcd &` (RTL sim, CPB = 16). In the SST tree pick tb_soc → dut.

| Shot | Signals | From – To | Shows |
|---|---|---|---|
| J19_axi_write.png | clk, awaddr, awvalid, awready, wdata, wstrb, wvalid, wready, bvalid, bready, bresp | 5520 – 5700 ns | AXI4-Lite write to the timer: AW+W in one clock, B one clock later (OKAY) |
| J20_axi_read.png | araddr, arvalid, arready, rvalid, rready, rdata, rresp | 11110 – 11260 ns | Read of ADC_DATA (0x10): RDATA = 0xA0A0A0A0 |
| J21_apb_write.png | awaddr, awvalid, awready, bvalid, paddr, pwrite, pwdata, psel_uart, penable, pready_uart | 240 – 330 ns | Bridge: SETUP then ACCESS, PWDATA = 0x4F4F4F4F ('O') |
| J22_pipeline.png | u_cpu: pc, fd_instr, de_op, em_op, stall_id, ex_take, freeze, retire | 150 – 380 ns | freeze on bus wait, load-use stall, branch flush, retire pulses |
| J23_timer.png | pwm_out, cap_in, timer_irq, u_timer.u_timer.cnt (Analog → Step) | 25800 ns – 32 µs | Sawtooth 0..255, PWM 25 %, IRQ 3 clocks after cap_in at 31.41 µs |
| J24_adc.png | adc_sample, adc_dac, adc_cmp, u_adc.u_sar.done, result (Decimal) | 455 – 855 ns | SAR search 128,192,160,176,168,164,162,161 → 160 |
| K26_axi_wait.png | same as J20, after enabling `AXI_WAIT` in tb_soc.v line 22 | a timer read | ARVALID held 3 clocks until ARREADY (put the // back afterwards) |

## Added (report + presentation)
- gtkwave/J25_apb_read, J26_uart_tx, J27_uart_rx, J28_pwm (+ gtkw/*.gtkw each) — real GTKWave captures
- gtkwave_cropped/*.png — waveform area only (crop_gtkwave.py)
- soc_block_diagram_tb.png — top-down block diagram for the report
- report/build_report.py → P5_Report_LeKyDung_SE190745.docx / .pdf (21 pages)
- report/build_slides.py → P5_Presentation_LeKyDung_SE190745.pptx (18 slides, speaker notes, 15 min)
