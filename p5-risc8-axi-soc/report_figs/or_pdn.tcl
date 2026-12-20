proc ctl {n v} { if {[catch {gui::set_display_controls $n visible $v} e]} {puts "CTLERR $n"} }
read_db /home/lekydung/p5-risc8-axi-soc/runs/run_100mhz_ssfix/21-openroad-generatepdn/risc8_soc_top.odb

gui::fit
save_image -area {-5 -5 306 317} -width 1800 /home/lekydung/p5-risc8-axi-soc/report_figs/or_pdn.png
exit
