% VALIDASI_CONVEYOR  Validasi silang independen (MATLAB / GNU Octave)
% Menyelesaikan sistem terkopel Pers. (3)-(4) + kendala a = alpha*R secara
% matriks linear untuk x = [a; alpha; dT], tanpa memakai rumus akhir (8)-(9),
% lalu mengintegrasikan dengan ode45 + deteksi kejadian v = v_target.
% Jalankan dari folder matlab/ :   validasi_conveyor
clear; clc; close all;

%% Parameter (Tabel I)
R = 0.2; m1 = 60; m2 = 60; m_sabuk = 20;
tau_motor = 84; tau_gesek = 4; v_target = 12; g = 10;
I_total = 0.5*m1*R^2 + 0.5*m2*R^2;                 % 2.4 kg m^2

%% Skenario: [M_beban, theta_deg]
skenario = [ 20 0; 120 0; 320 0; 20 -30; 20 30 ];
nama = {'20 kg, 0 deg','120 kg, 0 deg','320 kg, 0 deg','20 kg, -30 deg','20 kg, +30 deg'};

fprintf('%-16s %8s %8s %8s %10s %10s %10s\n','Skenario','a','alpha','dT','t_ode45','t_analitik','err_a');
figure('Name','Validasi MATLAB'); hold on; grid on;
for k = 1:size(skenario,1)
    M = skenario(k,1); th = skenario(k,2);
    m_lurus = M + m_sabuk;
    F_grav  = m_lurus*g*sind(th);

    % x = [a; alpha; dT]
    A = [ 0        I_total   R;      % (3) I*alpha + R*dT = tau_motor - tau_gesek
          m_lurus  0        -1;      % (4) m*a - dT = -F_grav
         -1/R      1         0 ];    % kinematika alpha = a/R
    b = [tau_motor - tau_gesek; -F_grav; 0];
    x = A\b;
    a = x(1); alpha = x(2); dT = x(3);

    % ode45 dengan event v = v_target
    opts = odeset('Events',@(t,y) deal(y(1)-v_target, 1, 0), 'RelTol',1e-10,'AbsTol',1e-12);
    [t,y,te] = ode45(@(t,y) [a; y(1)], [0 14], [0; 0], opts);

    % pembanding analitik Pers. (8)-(9)
    a_an = ((tau_motor-tau_gesek)/R - F_grav)/(m_lurus + I_total/R^2);
    t_an = v_target/a_an;

    fprintf('%-16s %8.3f %8.3f %8.2f %10.5f %10.5f %10.1e\n', nama{k}, a, alpha, dT, te(1), t_an, abs(a-a_an));
    assert(abs(a-a_an) < 1e-9 && abs(te(1)-t_an) < 1e-4, 'Validasi gagal: %s', nama{k});
    plot(t, y(:,1), 'DisplayName', nama{k}); plot(te(1), v_target, 'ko', 'HandleVisibility','off');
end
xlabel('Waktu t (s)'); ylabel('Kecepatan sabuk v (m/s)'); legend('Location','southeast');
title('Validasi silang: matriks linear + ode45');
disp('Semua skenario lolos validasi (|da| < 1e-9, |dt| < 1e-4).');

%% Neraca energi (20 kg, +30 deg)
M = 20; th = 30; m_lurus = M + m_sabuk;
F_motor = (tau_motor - tau_gesek)/R; F_grav = m_lurus*g*sind(th);
a = (F_motor - F_grav)/(m_lurus + I_total/R^2); tt = v_target/a; s = 0.5*a*tt^2;
W = F_motor*s; Ep = F_grav*s; Ekr = 0.5*I_total*(v_target/R)^2; Ekt = 0.5*m_lurus*v_target^2;
fprintf('W=%.0f J | Ep=%.0f | Ek_rot=%.0f | Ek_tr=%.0f | sisa=%.2e J\n', W, Ep, Ekr, Ekt, W-Ep-Ekr-Ekt);
