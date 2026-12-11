"""Generate docs/esquematicos_driver.html: wiring of plans A (DRV8833), B (TB6612FNG), C (MX1508)."""
import pathlib, sys

OUT = pathlib.Path(sys.argv[1])

NX0, NX1, NY0, NY1 = 20, 170, 40, 300          # Nucleo block
DX0, DX1 = 340, 530                            # driver block x
MX, MY, MR = 760, 150, 30                      # motor
ROD = (700, 30, 815, 270)                      # dashed rod region


def txt(x, y, s, cls='lbl', anchor='start'):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{s}</text>'


def line(pts, cls):
    p = ' '.join(f'{x},{y}' for x, y in pts)
    return f'<polyline points="{p}" class="w {cls}"/>'


def dot(x, y, cls):
    return f'<circle cx="{x}" cy="{y}" r="3.5" class="dot {cls}"/>'


def pin(x, y):
    return f'<circle cx="{x}" cy="{y}" r="3" class="pin"/>'


def schematic(name, sub, left, right, dy1, power_labels, nuc_rows, aria):
    """left: list of (pin, y, source) source in D10/D11/3V3/None; right: list of (pin, y, wire 1/2)."""
    s = []
    # rod region
    x0, y0, x1, y1 = ROD
    s.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="8" class="rod"/>')
    s.append(txt((x0 + x1) // 2, y0 + 18, 'na haste', 'zone', 'middle'))
    # Nucleo
    s.append(f'<rect x="{NX0}" y="{NY0}" width="{NX1-NX0}" height="{NY1-NY0}" rx="6" class="board"/>')
    s.append(txt((NX0 + NX1) // 2, NY0 + 24, 'NUCLEO', 'boardt', 'middle'))
    s.append(txt((NX0 + NX1) // 2, NY0 + 42, 'L476RG', 'boardt', 'middle'))
    for p, y in nuc_rows.items():
        s.append(txt(NX1 - 10, y + 4, p, 'boardpin', 'end'))
        s.append(pin(NX1, y))
    s.append(txt(95, NY1 - 14, 'GND', 'boardpin', 'middle'))
    s.append(pin(95, NY1))
    # driver
    s.append(f'<rect x="{DX0}" y="{NY0}" width="{DX1-DX0}" height="{dy1-NY0}" rx="6" class="drv"/>')
    s.append(txt((DX0 + DX1) // 2, NY0 + 15, name, 'drvt', 'middle'))
    s.append(txt((DX0 + DX1) // 2, NY0 + 29, sub, 'small', 'middle'))
    # left pins + wires from the Nucleo
    groups = {}
    for p, y, src in left:
        s.append(txt(DX0 + 10, y + 4, p, 'pinl'))
        s.append(pin(DX0, y))
        if src:
            groups.setdefault(src, []).append(y)
    cls = {'D10': 's1', 'D11': 's2', '3V3': 'v33'}
    bus_x = {'D10': 250, 'D11': 250, '3V3': 290}
    for src, ys in groups.items():
        sy = nuc_rows[src]
        bx = bus_x[src]
        s.append(line([(NX1, sy), (bx, sy)], cls[src]))
        lo, hi = min(ys + [sy]), max(ys + [sy])
        if lo != hi:
            s.append(line([(bx, lo), (bx, hi)], cls[src]))
        for y in ys:
            s.append(line([(bx, y), (DX0, y)], cls[src]))
            if len(ys) > 1 or y != sy:
                s.append(dot(bx, y, cls[src]))
        if len(ys) > 1 or ys[0] != sy:
            s.append(dot(bx, sy, cls[src]))
    lab = {'D10': 'D10 · PWM', 'D11': 'D11 · PWM', '3V3': '3V3'}
    for src in groups:
        s.append(txt(NX1 + 12, nuc_rows[src] - 7, lab[src], 'wl ' + cls[src]))
    # right pins -> motor
    ends = {1: (MX - 26, MY - 15), 2: (MX - 26, MY + 15)}
    jx = {1: 590, 2: 615}
    rg = {}
    for p, y, w in right:
        s.append(txt(DX1 - 10, y + 4, p, 'pinl', 'end'))
        s.append(pin(DX1, y))
        rg.setdefault(w, []).append(y)
    for w, ys in rg.items():
        x = jx[w]
        for y in ys:
            s.append(line([(DX1, y), (x, y)], 'mo'))
        lo, hi = min(ys), max(ys)
        if lo != hi:
            s.append(line([(x, lo), (x, hi)], 'mo'))
            for y in ys:
                s.append(dot(x, y, 'mo'))
        ey = ends[w][1]
        s.append(line([(x, (lo + hi) // 2), (660 if w == 1 else 650, (lo + hi) // 2),
                       (660 if w == 1 else 650, ey), ends[w]], 'mo'))
        if lo != hi:
            s.append(dot(x, (lo + hi) // 2, 'mo'))
    # 100 nF across the motor, just before the rod
    cx = 682
    s.append(line([(cx, MY - 15), (cx, MY - 4)], 'mo'))
    s.append(line([(cx - 8, MY - 4), (cx + 8, MY - 4)], 'cap'))
    s.append(line([(cx - 8, MY + 4), (cx + 8, MY + 4)], 'cap'))
    s.append(line([(cx, MY + 4), (cx, MY + 15)], 'mo'))
    s.append(dot(cx, MY - 15, 'mo'))
    s.append(dot(cx, MY + 15, 'mo'))
    s.append(txt(cx - 12, MY + 34, '100 nF', 'small', 'end'))
    s.append(f'<circle cx="{MX}" cy="{MY}" r="{MR}" class="motor"/>')
    s.append(txt(MX, MY + 6, 'M', 'drvt', 'middle'))
    s.append(txt(MX, MY + MR + 20, 'motor', 'small', 'middle'))
    s.append(txt(MX, MY + MR + 34, 'do ventilador', 'small', 'middle'))
    s.append(txt(612, 210, 'fio 26 AWG', 'small', 'middle'))
    # power: driver bottom pins, caps, supply
    vx, gx = 375, 495
    vm, gn = power_labels
    s.append(txt(vx, dy1 - 10, vm, 'pinl', 'middle'))
    s.append(txt(gx, dy1 - 10, gn, 'pinl', 'middle'))
    s.append(pin(vx, dy1))
    s.append(pin(gx, dy1))
    fy0, fy1 = dy1 + 70, dy1 + 115
    s.append(f'<rect x="{DX0}" y="{fy0}" width="{DX1-DX0}" height="{fy1-fy0}" rx="6" class="psu"/>')
    s.append(txt((DX0 + DX1) // 2, fy0 + 28, 'Fonte 5 V / 2 A', 'drvt', 'middle'))
    s.append(txt(vx, fy0 - 6, '+', 'pinl', 'middle'))
    s.append(txt(gx + 12, fy0 - 6, '−', 'pinl', 'middle'))
    s.append(line([(vx, dy1), (vx, fy0)], 'p5'))
    s.append(line([(gx, dy1), (gx, fy0)], 'gnd'))
    cy = dy1 + 28
    s.append(line([(vx, cy), (430, cy)], 'p5'))
    s.append(line([(430, cy - 9), (430, cy + 9)], 'cap'))
    s.append(line([(439, cy - 9), (439, cy + 9)], 'cap'))
    s.append(line([(439, cy), (gx, cy)], 'gnd'))
    s.append(dot(vx, cy, 'p5'))
    s.append(dot(gx, cy, 'gnd'))
    s.append(txt(434, cy + 26, '1000 µF + 100 nF', 'small', 'middle'))
    s.append(txt(vx - 8, dy1 + 56, '+5 V', 'wl p5', 'end'))
    # common ground: Nucleo GND -> supply negative
    gy = fy1 + 25
    s.append(line([(95, NY1), (95, gy), (560, gy), (560, cy + 12), (gx, cy + 12)], 'gnd'))
    s.append(dot(gx, cy + 12, 'gnd'))
    s.append(txt(110, gy - 8, 'GND comum (obrigatório)', 'wl gnd'))
    h = gy + 20
    return (f'<svg viewBox="0 0 830 {h}" role="img" aria-label="{aria}" '
            f'xmlns="http://www.w3.org/2000/svg">' + ''.join(s) + '</svg>')


svg_a = schematic(
    'DRV8833', 'módulo ponte H dupla',
    left=[('IN1', 80, 'D10'), ('IN3', 105, 'D10'), ('IN2', 150, 'D11'), ('IN4', 175, 'D11'),
          ('EEP (nSLEEP)', 220, '3V3'), ('ULT (nFAULT)', 250, None)],
    right=[('OUT1', 80, 1), ('OUT3', 105, 1), ('OUT2', 150, 2), ('OUT4', 175, 2)],
    dy1=300, power_labels=('VCC (VM)', 'GND'),
    nuc_rows={'D10': 92, 'D11': 162, '3V3': 220},
    aria='Plano A: D10 nas entradas IN1 e IN3, D11 em IN2 e IN4, EEP no 3V3; OUT1+OUT3 e OUT2+OUT4 '
         'vão aos dois fios do motor; VCC no +5 V da fonte com 1000 µF e 100 nF; GND comum.')

svg_b = schematic(
    'TB6612FNG', 'módulo driver duplo',
    left=[('AIN1', 80, 'D10'), ('BIN1', 105, 'D10'), ('AIN2', 150, 'D11'), ('BIN2', 175, 'D11'),
          ('PWMA', 210, '3V3'), ('PWMB', 232, '3V3'), ('STBY', 254, '3V3'), ('VCC (lógica)', 276, '3V3')],
    right=[('AO1', 80, 1), ('BO1', 105, 1), ('AO2', 150, 2), ('BO2', 175, 2)],
    dy1=320, power_labels=('VM', 'GND'),
    nuc_rows={'D10': 92, 'D11': 162, '3V3': 243},
    aria='Plano B: D10 em AIN1 e BIN1, D11 em AIN2 e BIN2; PWMA, PWMB, STBY e VCC no 3V3; AO1+BO1 e '
         'AO2+BO2 aos fios do motor; VM no +5 V da fonte com capacitores; GND comum.')

svg_c = schematic(
    'MX1508', 'mini ponte H dupla',
    left=[('IN1', 80, 'D10'), ('IN3 (opc.)', 105, 'D10'), ('IN2', 150, 'D11'), ('IN4 (opc.)', 175, 'D11')],
    right=[('MOTOR-A 1', 80, 1), ('MOTOR-B 1', 105, 1), ('MOTOR-A 2', 150, 2), ('MOTOR-B 2', 175, 2)],
    dy1=230, power_labels=('+', '−'),
    nuc_rows={'D10': 92, 'D11': 162},
    aria='Plano C: D10 em IN1 (e IN3), D11 em IN2 (e IN4); saídas MOTOR-A (e MOTOR-B) aos fios do motor; '
         'pino + no +5 V da fonte com capacitores; pino − no GND comum.')

import re
html = OUT.read_text(encoding='utf-8')
for key, svg in (('A', svg_a), ('B', svg_b), ('C', svg_c)):
    # each drawing sits between <!--SVG_X--> and <!--/SVG_X-->, so it can be regenerated
    pat = re.compile(rf'<!--SVG_{key}-->.*?<!--/SVG_{key}-->', re.S)
    html, n = pat.subn(lambda m: f'<!--SVG_{key}-->{svg}<!--/SVG_{key}-->', html)
    assert n == 1, key
OUT.write_text(html, encoding='utf-8')
print('ok', len(html))
