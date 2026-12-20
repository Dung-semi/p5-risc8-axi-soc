#!/usr/bin/env bash
# =============================================================================
# final_check.sh  -  Part R: one-page final check of the whole P5 project
#     bash scripts/final_check.sh          # re-runs the fast checks, reads the rest
# Re-runs: compile, RTL simulation, the 5 experiments (Icarus, ~1 min).
# Reads  : synthesis, STA, LEC, GLS reports/logs, and the LibreLane runs
#          (run_100mhz_ssfix = final layout, run_200mhz = Part Q experiment).
# Prints one PASS/FAIL line per check and "P5 FINAL CHECK: ALL PASS" at the end.
# =============================================================================
set -uo pipefail
cd "$(dirname "$0")/.."
FINAL_RUN=${FINAL_RUN:-runs/run_100mhz_ssfix}
FAST_RUN=${FAST_RUN:-runs/run_200mhz}
fails=0
row() { printf "%-44s %-40s %s\n" "$1" "$2" "$3"; [ "$3" = PASS ] || [ "$3" = "PASS (expected FAIL)" ] || fails=$((fails+1)); }
ok()  { if eval "$1"; then echo PASS; else echo FAIL; fi; }

echo "P5 final check  ($(date '+%Y-%m-%d %H:%M'))"
printf -- '-%.0s' {1..100}; echo
nsrc=$(ls src/*.v | wc -l)
iverilog -g2005 -Wall -o /dev/null src/*.v > /tmp/p5_compile.log 2>&1; ce=$?
row "H  compile src/*.v with -Wall" "$nsrc files, exit $ce, $(wc -l < /tmp/p5_compile.log) msg" "$(ok "[ $ce -eq 0 ] && [ ! -s /tmp/p5_compile.log ]")"

sim=$(bash scripts/run_sim.sh 2>&1)
cpi=$(echo "$sim" | sed -n 's/.*CPI = \([0-9.]*\).*/\1/p')
proto=$(echo "$sim" | grep -c " 0 protocol errors")
row "I  RTL simulation" "CPI $cpi, AXI+APB clean: $proto/2" "$(ok "echo \"\$sim\" | grep -q 'TEST PASSED' && [ $proto -eq 2 ]")"

exp=$(bash scripts/run_experiments.sh 2>&1)
npass=$(echo "$exp" | grep -c "TEST PASSED")
row "K  experiments (forwarding, wait states)" "$npass/5 passed" "$(ok "[ $npass -eq 5 ]")"

cells=$(grep -c sky130_fd_sc_hd results/risc8_soc_top.synth.v 2>/dev/null || echo 0)
row "L  synthesis" "$cells Sky130 cells, $(grep -o 'reported [0-9]* problems' logs/synth.log 2>/dev/null | head -1)" "$(ok "[ $cells -gt 0 ] && grep -q 'reported 0 problems' logs/synth.log")"

met=$(grep -c "TIMING MET" reports/sta_presynth.rpt 2>/dev/null)
row "M  pre-layout STA @100 MHz (tt)" "$(grep -E 'Setup  WNS|Hold   WNS' reports/sta_presynth.rpt | awk '{printf "%s %s  ", $1, $4}')" "$(ok "[ ${met:-0} -ge 1 ]")"

row "N  LEC (RTL == netlist)" "$(grep -o '[0-9]* are proven and [0-9]* are unproven' reports/lec_status.txt)" "$(ok "grep -q 'Equivalence successfully proven' reports/lec_status.txt")"
row "N  GLS, synthesis netlist" "$(grep -c 'uart_tx line' logs/gls.log) UART lines" "$(ok "grep -q 'TEST PASSED' logs/gls.log")"
row "N  GLS, routed netlist ($(basename $FINAL_RUN))" "$(grep -c 'uart_tx line' logs/gls_routed.log 2>/dev/null) UART lines" "$(ok "grep -q 'TEST PASSED' logs/gls_routed.log 2>/dev/null")"

for c in tt ss; do
  s=$(./scripts/signoff_summary "$FINAL_RUN" $c 2>&1)
  ws=$(echo "$s" | awk '/^Setup worst slack/{print $5}'); wh=$(echo "$s" | awk '/^Hold worst slack/{print $5}')
  nfail=$(echo "$s" | grep -c " FAIL$")
  row "P  signoff @100 MHz, $c corners" "setup $ws  hold $wh  ($nfail FAIL lines)" "$(ok "[ $nfail -eq 0 ]")"
done
s=$(./scripts/signoff_summary "$FAST_RUN" ss 2>&1); ws=$(echo "$s" | awk '/^Setup worst slack/{print $5}')
r=$(ok "echo \"\$s\" | grep -q '^Setup worst slack.*FAIL'"); [ "$r" = PASS ] && r="PASS (expected FAIL)"
row "Q  200 MHz must FAIL at ss (WITH error)" "ss setup $ws" "$r"

gds="$FINAL_RUN/final/gds/risc8_soc_top.gds"
row "R  GDSII exists" "$(du -h "$gds" 2>/dev/null | cut -f1) $gds" "$(ok "[ -s '$gds' ]")"
printf -- '-%.0s' {1..100}; echo
if [ $fails -eq 0 ]; then echo "P5 FINAL CHECK: ALL PASS"; else echo "P5 FINAL CHECK: $fails FAILED"; exit 1; fi
