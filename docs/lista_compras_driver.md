# Lista de compras — novo driver do ventilador (SOS Eletrônica)

Objetivo: acionar o motor do ventilador nos **dois sentidos, até o máximo**, com a fonte de **5 V / 2 A** e os sinais de **3,3 V** da NUCLEO-L476RG, **sem aquecer** como o L9110H.

O L9110H perde ~1 V ou mais em cada lado, esquenta e entrega pouco ao motor. A troca é por uma ponte H com **MOSFETs**, que funcione a partir de **5 V**.

## Regras para escolher na loja

| Serve (5 V, lógica de 3,3 V) | **Não** serve |
|---|---|
| **DRV8833** (2,7 a 10,8 V) | **DRV8871**: mínimo de 6,5 V (era sugestão errada do relatório parcial) |
| **TB6612FNG** (2,5 a 13,5 V) | **L298N** (módulo grande com dissipador): bipolar, perde ~2 V |
| **MX1508** (2 a 9,6 V), mais fraco | **L293D**: bipolar, perde ~1,5 a 2,5 V |
| | **BTS7960** e **VNH2SP30**: mínimo de ~5,5 V, grandes e pesados para este motor |
| | Módulo "IRF520": não conduz com 3,3 V no gate |
| | L9110 / L9110S / HG7881: é o que temos hoje |

Atenção: o MX1508 às vezes é vendido como "mini ponte H L298N". O chip é o MX1508, não um L298N, e esse serve.

## Compra principal

Ordem de preferência: A, B, C. Leve o primeiro que tiver. Se houver os dois, leve **2× A + 1× B**: um sobressalente e um plano B.

| # | Item | Qtd. | Para quê |
|---|---|---|---|
| A | **Módulo ponte H dupla DRV8833** (placa vermelha/azul, pinos IN1..IN4, OUT1..OUT4, VCC, GND, EEP/SLP) | 2 | Plano A: substitui o L9110H **sem mudar o firmware** (mesmo controle IN1/IN2 por PWM). 1,5 A RMS e 2 A de pico por canal; com os 2 canais em paralelo, ~3 A. Tem proteção térmica e de sobrecorrente |
| B | **Módulo driver TB6612FNG** | 1 | Plano B: 1,2 A contínuos e 3,2 A de pico por canal; em paralelo, 2,4 A contínuos. Também funciona **sem mudar o firmware**, com a ligação abaixo |
| C | **Módulo MX1508** ("ponte H dupla mini") | 1 | Plano C: drop-in como o DRV8833, mas mais fraco (1,5 A, 2,5 A de pico) |

## Itens comuns (levar de qualquer jeito)

| Item | Qtd. | Para quê |
|---|---|---|
| Capacitor eletrolítico **1000 µF / 16 V** (ou 470 a 2200 µF, ≥ 10 V) | 2 | No VM/GND do driver: segura os picos de corrente das inversões, já que a fonte só dá 2 A |
| Capacitor cerâmico **100 nF** (104) | 5 | Um no VM do driver e um nos terminais do motor (ruído) |
| **Borne KRE 2 vias** (passo 5 mm) | 3 | Fonte → driver e driver → motor. Os **fios de potência não devem passar pelas trilhas da protoboard**, cujos contatos aguentam ~1 A e esquentam |
| **Fio de silicone 26 AWG** (vermelho e preto), ou cabinho flexível 24 a 26 AWG | 2 m de cada | Motor na haste: flexível, leve e aguenta os picos. Trançar o par |
| **Cabo flat 6 ou 8 vias** (28 AWG) **ou** fio de silicone 28 a 30 AWG | 1 m | IMU na haste (VCC, GND, SDA, SCL). No cabo flat, pôr GND entre SDA e SCL. Dobra fácil num plano: alinhar a dobra com o eixo do pivô |
| **Termorretrátil** 2 a 3 mm | 1 kit / 1 m | Isolar emendas e prender o feixe |
| **Barra de pinos macho** 1×40 | 1 | Soldar no módulo do driver, se vier sem pinos |
| **Jumpers** macho-macho e macho-fêmea | 1 kit | Sinais entre a Nucleo e a protoboard |
| Estanho / solda | se precisar | Emendas do motor |
| **Fusível rearmável PTC ~1,5 A** (hold) | 2 | Opcional: protege fonte e driver se o motor travar ou houver curto |

## Opcionais, se sobrar orçamento

| Item | Qtd. | Para quê |
|---|---|---|
| **Motor DC 130** (3 a 6 V), eixo de 2 mm | 1 a 2 | Sobressalente, ou para testar mais empuxo com a mesma hélice. Pesar antes de pôr na haste |
| Hélice de 75 mm para eixo de 2 mm | 1 | Sobressalente |

## Plano D: montar eu mesmo (se não houver nenhum CI acima)

**Relé para o sentido + MOSFET para a intensidade.** É a montagem mais simples e segura de fazer à mão, sem risco de curto entre transistores. Exige uma pequena mudança no firmware: o relé só troca de sentido com o PWM em zero.

| Item | Qtd. |
|---|---|
| **Módulo relé 2 canais 5 V** (ou 1 relé **DPDT** 5 V + transistor BC337 + diodo 1N4148 + resistor 1 kΩ) | 1 |
| **MOSFET canal N de nível lógico**: **IRLZ44N**, IRLB8721 ou IRL540N (o "L" no nome é obrigatório; **não** IRF540/IRFZ44N) | 2 (1 sobressalente) |
| **Diodo Schottky 1N5819** (ou 1N5822) | 2 |
| Resistor 100 Ω e 10 kΩ | 2 de cada |

Ligação do plano D:
- O MOSFET chaveia o lado de baixo: dreno → "−" da ponte de relés; fonte do MOSFET → GND.
- O relé DPDT inverte os dois fios do motor.
- Diodo 1N5819 do dreno (anodo) para +5 V (catodo).
- Gate ← D10 por 100 Ω, com 10 kΩ do gate ao GND.
- Relé ← D11.
- O PWM sai em ~1 a 4 kHz com o IRLZ44N.

Ponte H com 4 transistores discretos **não** é recomendada para um primeiro protótipo, por três motivos: risco de curto (*shoot-through*), MOSFET P que precisa de mais tensão no gate, e transistores bipolares/Darlington (TIP120/125) que perdem ~2 V.

## Ligação do plano A (DRV8833) — sem mudar o firmware

```
Fonte +5 V ──┬── VCC (VM) do DRV8833 ──┬── 1000 µF (+) ──┐
             │                         └── 100 nF ───────┤
Fonte GND ───┴── GND do DRV8833 ── GND da Nucleo ────────┘ (terra comum)

D10 (PB6, TIM4_CH1) ── IN1  (e IN3, se usar os 2 canais em paralelo)
D11 (PA7, TIM3_CH2) ── IN2  (e IN4, se em paralelo)
EEP / SLP (nSLEEP)  ── 3V3 da Nucleo (ou o jumper da placa); em nível baixo o driver fica desligado
OUT1 (+ OUT3)  ──────── motor fio 1   (100 nF entre os fios do motor)
OUT2 (+ OUT4)  ──────── motor fio 2
```

- Funciona sem mudar o firmware: o firmware já gera PWM em IN1 com IN2 = 0 (um sentido) ou o inverso (outro sentido), que é o modo de controle do DRV8833.
- Os dois canais em paralelo (IN1 com IN3, IN2 com IN4, OUT1 com OUT3, OUT2 com OUT4) dobram a corrente. O datasheet permite.
- Algumas placas não têm o pino EEP e já vêm habilitadas.

## Ligação do plano B (TB6612FNG) — também sem mudar o firmware

```
VM   ← +5 V da fonte (com 1000 µF + 100 nF)      VCC  ← 3V3 da Nucleo      GND ← GND comum
AIN1 ← D10      AIN2 ← D11      PWMA ← 3V3 (fixo)      STBY ← 3V3 (fixo)
AO1, AO2 → motor
paralelo: BIN1 ← D10, BIN2 ← D11, PWMB ← 3V3; BO1 junto de AO1, BO2 junto de AO2
```

Com PWMA em nível alto, IN1 = PWM e IN2 = 0 alternam entre "gira" e "solto", exatamente como o L9110H.

## Antes de comprar (hoje à noite, 5 minutos)

1. **Meça a resistência do motor** em Ω, com o multímetro nos dois fios do motor desligado do módulo. A corrente de partida ou rotor travado é ≈ 5 V ÷ R:
   - **R ≥ 3 Ω** (≤ 1,7 A): DRV8833 com 1 canal já serve.
   - **2 a 3 Ω** (até 2,5 A): DRV8833 ou TB6612 com os **2 canais em paralelo**.
   - **R < 2 Ω** (> 2,5 A): canais em paralelo **e** PTC. A fonte de 2 A vai cair nos picos: use o capacitor de 1000 µF ou mais.
2. Confirme a bitola do eixo e da hélice, se for comprar motor sobressalente.

## O que muda na montagem

- **Tirar o módulo L9110H da haste:** dessoldar os dois fios do motor da placa do ventilador e ligá-los ao novo driver na protoboard, fora da haste. A placa do módulo sai da haste e ela fica mais leve.
- **Trocar só o chip do módulo não é viável:** não existe ponte H com MOSFETs comum no mesmo encapsulamento e com a mesma pinagem do L9110 (SOP-8), e o retrabalho SMD é delicado. Use o módulo só como suporte mecânico, se quiser.
- **Na haste ficam só o motor e a IMU.** Os fios saem na altura do pivô, ao longo do eixo de giro.
- **Depois de montar**, refazer na bancada:
  - `teste_bancada.py motor`, que dá a nova zona morta e a tensão em carga;
  - `empuxo`, nos dois sentidos;
  - `sinal`, porque a polaridade do motor pode inverter `msign`.
- **Firmware:** voltar aos padrões bidirecionais (`ulim -1 1`, integrador com limite negativo) e, se o driver não esquentar, `dmax 100`.
