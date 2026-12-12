"""Linear analysis of the aeropendulum for the final report.

Plant G(s) = (L/J) / (s^2 + (b/J) s - m g h / J), optional actuator lag 1/(tau_m s + 1),
PID with the derivative on the measurement (as in the firmware).

    python relatorio/figuras/gera_analise.py
        -> relatorio/figuras/fig_analise_polos.png, fig_analise_resposta.png
           and the numbers used in the text (printed).
"""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))

# Parameters (same as simulacao/parametros_aeropendulo.m)
m, h, L, J, b, g, tau_m = 0.145, 0.069, 0.212, 1.10e-3, 5e-4, 9.81, 0.03
F_max, F_min = 0.088, -4e-3 * 9.81
wn, zeta, alpha = 8.0, 0.9, 2.0

a = m * g * h / J
N = np.array([L / J])
D = np.array([1.0, b / J, -a])

# Pole placement: s^3 + (b/J + Kd L/J) s^2 + (Kp L/J - a) s + Ki L/J = desired
des = np.polymul([1, 2 * zeta * wn, wn ** 2], [1, alpha * wn])
Kd = (des[1] - b / J) * J / L
Kp = (des[2] + a) * J / L
Ki = des[3] * J / L


def closed_loop(with_lag):
    """Return (phi/r, u/r) transfer functions and the characteristic polynomial."""
    den_p = np.polymul(D, [tau_m, 1]) if with_lag else D
    char = np.polyadd(np.polymul([1, 0], den_p), np.polymul(N, [Kd, Kp, Ki]))
    phi = signal.TransferFunction(np.polymul(N, [Kp, Ki]), char)
    u = signal.TransferFunction(np.polymul(den_p, [Kp, Ki]), char)
    return phi, u, char


def metrics(t, y):
    yf = y[-1]
    over = (y.max() - yf) / yf * 100
    out = np.where(np.abs(y - yf) > 0.02 * abs(yf))[0]
    ts = t[out[-1] + 1] if len(out) else 0.0
    i10, i90 = np.argmax(y >= 0.1 * yf), np.argmax(y >= 0.9 * yf)
    return over, ts, t[i90] - t[i10]


print(f'G(s) = {L/J:.2f} / (s^2 + {b/J:.4f} s - {a:.2f})')
print('open-loop poles:', np.roots(D))
print(f'Kp={Kp:.4f} Ki={Ki:.4f} Kd={Kd:.4f}  zero at {-Ki/Kp:.3f}')

t = np.linspace(0, 2.0, 4001)
res = {}
for lag in (False, True):
    phi, u, char = closed_loop(lag)
    _, y = signal.step(phi, T=t)
    _, uu = signal.step(u, T=t)
    res[lag] = (y, uu, np.roots(char))
    ov, ts, tr = metrics(t, y)
    print(f'lag={lag}: poles {np.round(np.roots(char), 2)}  Mp={ov:.1f}%  ts2%={ts:.2f}s  tr={tr:.3f}s  '
          f'u0/r={uu[0]:.3f} N/rad  u_peak/r={uu.max():.3f}')

# Largest reference step that keeps u inside the actuator range (linear, with lag)
upk = np.abs(res[True][1]).max()
print(f'step for u_peak = F_max: {np.degrees(F_max / upk):.2f} deg; for |F_min|: {np.degrees(-F_min / upk):.2f} deg')

# Open-loop fall from phi0 = 1 deg (linear and nonlinear, floor at 24 deg)
p_unst = np.roots(D).max()
t_fall = np.log(np.radians(24) / np.radians(1)) / p_unst
print(f'open-loop: time constant {1/p_unst:.3f} s, linear time 1 -> 24 deg: {t_fall:.2f} s')


def rod(tt, x):
    return [x[1], (m * g * h * np.sin(x[0]) - b * x[1]) / J]


from scipy.integrate import solve_ivp
hit = lambda tt, x: abs(x[0]) - np.radians(24)
hit.terminal = True
sol = solve_ivp(rod, [0, 1.5], [np.radians(1), 0], events=hit, max_step=1e-3)
print(f'nonlinear open-loop: hits the floor at {sol.t[-1]:.2f} s')

plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': 0.3})

# Figure 1: pole map
fig, ax = plt.subplots(figsize=(6.2, 3.0))
ol = np.roots(D)
ax.plot(ol.real, ol.imag, 'kx', ms=9, mew=2, label='malha aberta $G(s)$')
p0 = res[False][2]
ax.plot(p0.real, p0.imag, 'o', mfc='none', mec='tab:blue', ms=8, mew=1.6, label=r'malha fechada (projeto, sem $\tau_m$)')
p1 = res[True][2]
ax.plot(p1.real, p1.imag, 's', mfc='none', mec='tab:red', ms=6, mew=1.4, label=r'malha fechada (com $\tau_m=0{,}03$ s)')
ax.plot([-Ki / Kp], [0], 'o', color='tab:green', ms=6, label=r'zero de $K_p s + K_i$')
ax.axvline(0, color='k', lw=0.8)
ax.set_xlabel('Re (rad/s)')
ax.set_ylabel('Im (rad/s)')
ax.set_xlim(-20, 12)
ax.legend(fontsize=7.5, loc='upper left')
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'fig_analise_polos.png'), dpi=200)

# Figure 2: open-loop fall and closed-loop step (angle and control)
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6))
tl = np.linspace(0, sol.t[-1], 300)
axs[0].plot(sol.t, np.degrees(sol.y[0]), 'k', label='não linear')
axs[0].plot(tl, np.degrees(np.radians(1) * np.cosh(p_unst * tl)), 'k--', lw=0.9, label='linear (aprox.)')
axs[0].axhline(24, color='gray', ls=':')
axs[0].set_title(r'(a) malha aberta, $\phi_0=1^\circ$', fontsize=9)
axs[0].set_xlabel('t (s)')
axs[0].set_ylabel(r'$\phi$ ($^\circ$)')
axs[0].set_ylim(0, 26)
axs[0].legend(fontsize=7)
for lag, c, lb in ((False, 'tab:blue', r'sem $\tau_m$'), (True, 'tab:red', r'com $\tau_m$')):
    y, uu, _ = res[lag]
    axs[1].plot(t, y, c, label=lb)
    axs[2].plot(t, uu * np.radians(1), c, label=lb)
axs[1].set_title(r'(b) degrau de $1^\circ$ em $\phi_r$', fontsize=9)
axs[1].set_xlabel('t (s)')
axs[1].set_ylabel(r'$\phi/\phi_r$')
axs[1].legend(fontsize=7)
axs[2].axhline(F_max, color='gray', ls='--', lw=0.8)
axs[2].text(1.95, F_max - 0.004, r'$F_{max}$', ha='right', va='top', fontsize=7)
axs[2].set_title(r'(c) sinal de controle $u$', fontsize=9)
axs[2].set_xlabel('t (s)')
axs[2].set_ylabel('u (N)')
axs[2].set_xlim(0, 2)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'fig_analise_resposta.png'), dpi=200)
print('ok')
