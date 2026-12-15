# Montagem do protótipo v2 — HW-166 (TB6612FNG) e estrutura de blocos

Material em mãos:
- módulo **HW-166**, que tem o chip TB6612FNG (plano B de `esquematicos_driver.html`);
- **motor novo de 12 V**, pequeno e leve, já com **1 m de fio**;
- capacitores: **2 cerâmicos** e **2 eletrolíticos**;
- fonte de 5 V / 2 A;
- NUCLEO-L476RG;
- IMU MPU-9250.

**Firmware:** não precisa mudar. Com o PWMA fixo no 3V3:

| AIN1 (D10) | AIN2 (D11) | Motor |
|---|---|---|
| PWM | 0 | gira em um sentido |
| 0 | PWM | gira no outro sentido |
| 0 | 0 | solto |

É o mesmo comportamento do L9110H.

## 1. Antes de ligar (5 minutos)

1. **Leia os capacitores:**
   - **Eletrolíticos:** anote os µF e a **tensão**. A tensão precisa ser **≥ 10 V**, ou ≥ 25 V se um dia o motor for ligado em 12 V. A faixa clara no corpo marca o **terminal negativo (−)**.
   - **Cerâmicos:** leia o código. `104` = 100 nF (ideal), `103` = 10 nF (serve no motor) e `102` = 1 nF (fraco demais).
2. **Meça a resistência do motor** com o multímetro nos dois fios. Um motor pequeno de 12 V costuma ter 10 a 40 Ω. Com 5 V, a corrente fica abaixo de 0,5 A, e **um canal do HW-166 basta** (1,2 A contínuos). Os dois canais em paralelo só são necessários se R < 4 Ω.
3. **Confira a serigrafia do HW-166.** A pinagem usual é:

```
lado 1:  PWMA  AIN2  AIN1  STBY  BIN1  BIN2  PWMB  GND
lado 2:  VM    VCC   GND   AO1   AO2   BO2   BO1   GND
```

## 2. Ligações (um canal, canal A)

| Pino do HW-166 | Liga em | Observação |
|---|---|---|
| **VM** | **+5 V da fonte** ou **+12 V** (seção 6) | potência do motor |
| **VCC** | **3V3 da Nucleo** (CN6 pino 4 ou CN7 pino 16) | lógica do chip. **Não** ligar em 5 V |
| **GND** (os dois) | **GND da fonte e GND da Nucleo** | terra comum, obrigatório |
| **STBY** | 3V3 | em nível baixo, o chip fica desligado |
| **PWMA** | 3V3 | fixo em nível alto; o PWM vem de AIN1/AIN2 |
| **AIN1** | **D10** (PB6) | PWM de um sentido |
| **AIN2** | **D11** (PA7) | PWM do outro sentido |
| **AO1 / AO2** | os dois fios do motor | se o sentido ficar trocado, use `msign`; não precisa trocar os fios |
| BIN1, BIN2, PWMB | GND, ou deixar soltos | canal B sem uso |
| BO1, BO2 | soltos | |

**Capacitores:**
- **Eletrolítico maior:** entre VM (+) e GND (−), **colado no módulo**. Ele segura os picos das inversões, porque a fonte só dá 2 A.
- **Eletrolítico de 10 µF:** em paralelo com o maior, também com a polaridade certa.
- **1 cerâmico:** entre VM e GND, também colado no módulo.
- **1 cerâmico:** soldado **nos terminais do motor**, para reduzir o ruído de escovas no fio de 1 m e na IMU.
- **Se um eletrolítico for de 10 000 µF (10 mF):** funciona, mas puxa um pico ao ligar a fonte. Ligue a fonte com o motor parado. Se a fonte "piscar" ou reiniciar, use só o de 10 µF mais o cerâmico.

**IMU (sem mudança):** VCC → 3V3, GND → GND, SDA → D14, SCL → D15.

**Fio da IMU alongado.** O I2C não foi feito para fio longo: a capacitância do cabo deixa as bordas lentas, e o motor induz ruído. Até ~1 m, a 100 kHz (a velocidade do firmware), costuma funcionar com estes cuidados:
- **trançar** o SDA com um GND e o SCL com o VCC ou outro GND. Em cabo flat, deixar um GND entre SDA e SCL;
- **afastar o fio da IMU do fio do motor** ao longo da haste: um de cada lado, sem trançar os dois juntos;
- usar o cerâmico nos terminais do motor (acima), que corta boa parte do ruído;
- se o teste `imu` mostrar erros de I2C, ruído alto ou falhas intermitentes, pôr **resistores de 4,7 kΩ** de SDA para 3V3 e de SCL para 3V3, **do lado da Nucleo**. A placa da IMU já tem pull-ups de ~10 kΩ, e em paralelo eles ficam mais fortes.
- **Antes de ligar, confira com o multímetro** se cada fio chega no pino certo (continuidade). Se SDA e SCL estiverem trocados, o `imu` não encontra a IMU: já aconteceu.

**Alimentação da Nucleo:** pelo USB, como antes. **Não** ligue o +5 V da fonte em nenhum pino de 5 V da Nucleo.

## 3. Na estrutura de blocos

1. **Tire o módulo L9110H e o ventilador antigo da montagem.** Na haste ficam só o motor novo, com a hélice, e a IMU.
2. **Motor no topo:**
   - o eixo da hélice fica **perpendicular à haste e no plano de tombamento**, de modo que o empuxo empurre a haste para um lado ou para o outro;
   - prenda com fita dupla face, abraçadeira ou cola quente num bloco, sem a hélice encostar em nada.
3. **IMU no bloco mais baixo, perto do pivô:**
   - de preferência com a mesma orientação de antes (placa no plano da haste);
   - bem presa, sem folga: vibração vira ruído no ângulo.
4. **Pivô:**
   - prenda o eixo da roda numa base fixa (blocos no piso ou uma tábua com peso), de forma que a torre **só tombe em um plano** e gire livre, sem atrito;
   - marque os batentes, onde a torre encosta.
5. **Fios:**
   - o fio do motor (1 m) e o da IMU descem pela haste e **saem na altura do pivô, ao longo do eixo**;
   - prenda-os à haste em 2 ou 3 pontos (fita);
   - deixe uma folga em "U" entre a haste e a protoboard: o fio não pode puxar a haste quando ela tomba.
6. **Protoboard, Nucleo e fonte ficam fora da haste.** A corrente do motor novo é baixa, então pode passar pela protoboard. Se algum contato esquentar, passe o +5 V e o GND direto no pino do módulo.

## 4. Testes, nesta ordem

**Com a Nucleo no USB e a fonte desligada:**

```
python app/teste_bancada.py placa
python app/teste_bancada.py imu
python app/teste_bancada.py eixos     # a IMU mudou de lugar: confirme up/side/giro
```

**Com a fonte ligada:**

```
python app/teste_bancada.py motor     # nova zona morta (motor de 12 V em 5 V parte mais tarde)
python app/teste_bancada.py empuxo    # nos dois sentidos, na balança
python app/teste_bancada.py sinal     # confere msign com a nova polaridade
```

- **Teto de PWM:** o TB6612 não aquece como o L9110H e o motor de 12 V recebe só 5 V, então pode liberar 100 % com `dmax 100` na serial.
- **Temperatura:** toque no chip após 1 minuto de vai e volta. Ele deve ficar no máximo morno.

## 5. Identificação (anotar e mandar)

| Grandeza | Como medir |
|---|---|
| m (massa total da parte que gira) | balança, com motor, hélice, IMU e fios até o pivô |
| h (altura do centro de massa) | equilibrar a torre deitada sobre uma aresta; medir do eixo do pivô até esse ponto |
| L (altura da hélice) | do eixo do pivô até o eixo do motor |
| J | pendurar a torre pelo pivô, de cabeça para baixo, e cronometrar 10 oscilações pequenas: T = tempo/10, J = m·g·h·T²/(4π²) |
| Fmax, Fmin | teste `empuxo` (gf) a 100 % |
| zona morta | teste `motor` |

Com esses números, recalculamos G(s), os ganhos e os limites do integrador (`simulacao/parametros_aeropendulo.m`) e passamos para a malha fechada:

```
ulim -1 1
ilim <Imin> <Imax>
pid <Kp> <Ki> <Kd>
```

## 6. Motor em 12 V (fonte de 12 V no VM)

O motor é de 12 V. Em 5 V, ele gira bem abaixo do nominal, e o empuxo cresce mais ou menos com o quadrado da rotação. Com a fonte de 12 V no **VM** do HW-166, que aceita até 13,5 V, o motor trabalha na tensão dele.

Muda **só** o fio do VM: **+12 V → VM**, **GND da fonte de 12 V → GND comum**. O resto fica igual:
- VCC, STBY e PWMA no 3V3;
- AIN1 no D10 e AIN2 no D11;
- Nucleo no USB.

**Antes de ligar:**

1. **Meça a fonte em vazio.** Ela precisa dar **no máximo 13,5 V**. Fontes de "12 V" às vezes dão 12,5 a 13 V sem carga, o que está OK. Acima de 13,5 V, não use. Se tiver plugue P4, confira a polaridade (normalmente o pino central é o +).
2. **Confira a tensão dos eletrolíticos: ≥ 16 V, ideal 25 V.** Um capacitor de 10 V ou 6,3 V **não pode** ficar nos 12 V, porque pode estourar.
3. **Corrente.** Com R medido, a corrente em regime é 12/R. Numa inversão de sentido, a corrente chega a ~2 × 12/R.
   - 12/R ≤ 1 A: um canal basta.
   - 12/R > 1 A: use **os dois canais em paralelo**: BIN1 → D10, BIN2 → D11, PWMB → 3V3, BO1 junto com AO1 e BO2 junto com AO2.
   - A fonte de 12 V precisa dar pelo menos essa corrente (veja a etiqueta).
4. **Isole os 12 V do resto:**
   - leve o +12 V **direto ao pino VM**, sem usar o barramento da protoboard onde passa o 3V3;
   - marque o fio de vermelho;
   - **com tudo desligado**, meça a continuidade entre VM e 3V3: tem que dar **aberto**.

   Um respingo de 12 V no 3V3 queima a Nucleo e a IMU.

**Ordem:**
- **para ligar:** USB primeiro, depois a fonte de 12 V. Sem o 3V3, o STBY fica baixo e o motor não gira;
- **para desligar:** fonte de 12 V primeiro, depois o USB.

**Testes:**
- comece com `motor` em rampa baixa;
- prenda bem o motor e a hélice, porque a rotação será bem maior. Mantenha os dedos longe;
- toque no chip depois de 1 minuto de vai e volta: no máximo morno. Se ele desligar sozinho, é a proteção térmica: passe para os dois canais em paralelo.
