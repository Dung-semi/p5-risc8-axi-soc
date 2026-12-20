proc ctl {n v} { if {[catch {gui::set_display_controls $n visible $v} e]} {puts "CTLERR $n"} }
read_db /home/lekydung/p5-risc8-axi-soc/runs/run_100mhz_ssfix/19-openroad-tapendcapinsertion/risc8_soc_top.odb
ctl "Layers/*" false; ctl "Nets/*" false; ctl "Instances/*" true; ctl "Shape types/Pins" true; ctl "Misc/Scale bar" true
gui::fit
save_image -area {-5 -5 306 317} -width 1800 /home/lekydung/p5-risc8-axi-soc/report_figs/or_floorplan.png
exit
