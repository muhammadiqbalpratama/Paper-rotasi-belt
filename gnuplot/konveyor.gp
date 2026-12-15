# Plot gnuplot mandiri (tanpa data eksternal) -- kurva v(t) analitik.
# Jalankan dari folder gnuplot/ :  gnuplot konveyor.gp
# Hasil: ../results/gnuplot_kecepatan.png, gnuplot_energi.png, gnuplot_encoder.png

# --- Parameter (Tabel I) ---
R = 0.2; m1 = 60.0; m2 = 60.0; ms = 20.0
tm = 84.0; tg = 4.0; vt = 12.0; g = 10.0
Itot  = 0.5*m1*R**2 + 0.5*m2*R**2
Fm    = (tm - tg)/R
pi    = 3.14159265358979

# --- Fungsi model ---
Fgrav(M,th) = (M+ms)*g*sin(th*pi/180.0)
acc(M,th)   = (Fm - Fgrav(M,th)) / (M + ms + Itot/R**2)
vel(t,M,th) = (acc(M,th)*t < vt) ? acc(M,th)*t : vt

set grid
set samples 3000
set key bottom right
set xlabel "Waktu t (s)"
set ylabel "Kecepatan sabuk v (m/s)"
set yrange [0:13]

# ---------- 1. Kecepatan: variasi beban & sudut ----------
set terminal pngcairo size 1200,450 font ",11"
set output "../results/gnuplot_kecepatan.png"
set multiplot layout 1,2
  set title "Variasi beban (θ = 0°)"
  set xrange [0:14]
  plot vel(x,20,0)  w l lw 2 t sprintf("20 kg (a=%.0f m/s²)",  acc(20,0)), \
       vel(x,120,0) w l lw 2 t sprintf("120 kg (a=%.0f m/s²)", acc(120,0)), \
       vel(x,320,0) w l lw 2 t sprintf("320 kg (a=%.0f m/s²)", acc(320,0))
  set title "Variasi sudut (beban 20 kg)"
  set xrange [0:8]
  plot vel(x,20,-30) w l lw 2 t sprintf("-30° (a=%.0f m/s²)", acc(20,-30)), \
       vel(x,20,0)   w l lw 2 t sprintf(" 0° (a=%.0f m/s²)",  acc(20,0)), \
       vel(x,20,30)  w l lw 2 t sprintf("+30° (a=%.0f m/s²)", acc(20,30))
unset multiplot

# ---------- 2. Neraca energi, tanjakan 30°, 20 kg ----------
a30 = acc(20,30); tt = vt/a30
s(t)    = 0.5*a30*t**2
W(t)    = Fm*s(t)/1000.0
Ep(t)   = Fgrav(20,30)*s(t)/1000.0
Ekr(t)  = 0.5*Itot*(a30*t/R)**2/1000.0
Ekt(t)  = 0.5*(20+ms)*(a30*t)**2/1000.0
set terminal pngcairo size 700,450 font ",11"
set output "../results/gnuplot_energi.png"
set title "Neraca energi, tanjakan 30° (beban 20 kg)"
set xrange [0:tt]; set yrange [0:15]; set ylabel "Energi (kJ)"
set key top left
plot W(x) w l lw 3 lc rgb "black" t "W motor", \
     Ep(x) w l lw 2 t "Ep gravitasi", \
     Ekr(x) w l lw 2 t "Ek rot drum", \
     Ekt(x) w l lw 2 t "Ek tr sabuk+beban", \
     (Ep(x)+Ekr(x)+Ekt(x)) w l lw 2 dt 2 lc rgb "red" t "Jumlah energi"

# ---------- 3. Galat kuantisasi encoder ----------
dv(ppr) = R*(2*pi/(4*ppr))/0.01
set terminal pngcairo size 600,450 font ",11"
set output "../results/gnuplot_encoder.png"
set title "Galat kuantisasi encoder (x4, Ts = 10 ms)"
set logscale xy; set xrange [80:6000]; set yrange [0.004:0.5]
set xlabel "Resolusi encoder (PPR)"; set ylabel "Δv (m/s)"
set key top right
plot dv(x) w l lw 2 t "Δv kuantisasi", 0.25 w l lw 2 dt 2 lc rgb "red" t "Ambang selip 0,25 m/s", \
     '+' using (500):(dv(500)) w p pt 5 ps 2 lc rgb "black" t "500 PPR (dipilih)"
unset output
