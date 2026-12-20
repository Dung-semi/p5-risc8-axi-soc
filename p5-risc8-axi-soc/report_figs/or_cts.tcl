proc ctl {n v} { if {[catch {gui::set_display_controls $n visible $v} e]} {puts "CTLERR $n"} }
read_db /home/lekydung/p5-risc8-axi-soc/runs/run_100mhz_ssfix/35-openroad-cts/risc8_soc_top.odb
ctl "Instances/*" false; ctl "Instances/StdCells/Sequential" true; ctl "Nets/*" false; ctl "Nets/Clock" true; ctl "Misc/Scale bar" true; select -type Net -name clknet* -highlight 0
gui::fit
save_image -area {-5 -5 306 317} -width 1800 /home/lekydung/p5-risc8-axi-soc/report_figs/or_cts.png
exit
