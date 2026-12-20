# =============================================================================
# Makefile  -  one-word commands for P5 (RISC8 5-stage + AXI4-Lite/APB SoC)
#   Ubuntu terminal : make sim | experiments | waves | final
#   tool-shell steps: make synth | sta | lec | gls | gls_routed
#       (inside `librelane --dockerized`, or from Ubuntu with TS="<wrapper>")
#   layout (Ubuntu) : make flow | flow_ssfix | flow_200 ; make summary
# =============================================================================
CXX      ?= g++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra
TS       ?=
LIBRELANE?= librelane --dockerized
PY       ?= $(HOME)/ll-venv/bin/python -I

.PHONY: sim experiments waves synth sta lec gls gls_routed flow flow_ssfix flow_200 summary final tools clean

tools: scripts/signoff_summary
scripts/signoff_summary: scripts/signoff_summary.cpp
	$(CXX) $(CXXFLAGS) -o $@ $<

sim:
	bash scripts/run_sim.sh
experiments:
	bash scripts/run_experiments.sh
waves: sim
	$(PY) report_figs/plot_waves.py sim/tb_soc.vcd report_figs

synth:
	$(TS) bash scripts/run_synth.sh
sta:
	$(TS) bash scripts/run_sta.sh
lec:
	$(TS) bash scripts/run_lec.sh
gls:
	$(TS) bash scripts/run_gls.sh
gls_routed:
	$(TS) bash scripts/run_gls.sh runs/run_100mhz_ssfix/final/nl/risc8_soc_top.nl.v

flow:
	$(LIBRELANE) --run-tag run_100mhz config.json
flow_ssfix:
	$(LIBRELANE) --run-tag run_100mhz_ssfix config_ssfix.json
flow_200:
	$(LIBRELANE) --run-tag run_200mhz config_200mhz.json

summary: tools
	./scripts/signoff_summary runs/run_100mhz_ssfix
	./scripts/signoff_summary runs/run_100mhz_ssfix ss
final: tools
	bash scripts/final_check.sh

clean:
	rm -rf sim results reports scripts/signoff_summary
