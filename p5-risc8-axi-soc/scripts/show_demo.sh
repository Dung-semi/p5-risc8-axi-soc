#!/bin/bash
# Mo tat ca cong cu de demo sau thuyet trinh P5
P=~/p5-risc8-axi-soc; cd $P
L=/tmp/p5show; mkdir -p $L
run(){ n=$1; shift; setsid nohup "$@" >"$L/$n.log" 2>&1 < /dev/null & echo "$n pid $!"; sleep 1; }
# Code (VS Code) + schematic + layout mo truoc (nam duoi)
run code   code $P $P/src/risc8_soc_top.v $P/src/axil2apb.v $P/src/axil_interconnect.v
run sch_top  xdot report_figs/schem_top.dot
run sch_bridge xdot report_figs/schem_axil2apb.dot
run sch_adc  xdot report_figs/schem_adc_sar.dot
LYP=$HOME/.ciel/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A/libs.tech/klayout/tech/sky130A.lyp
run klayout klayout -l $LYP runs/run_100mhz_ssfix/final/gds/risc8_soc_top.gds
# Song: 1 cua so, chia nhom AXI/APB/UART/PWM/ADC/CPU
run gtkwave gtkwave gtkw/P5_demo.gtkw
