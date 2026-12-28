================================================================================
LED DRIVER CHANNEL SIMULATION - led-strip-driver-5ch
================================================================================
Main file: Channel_0060.asc (modified copy of Channel.asc)
The original Channel.asc has NOT been modified.
Project documentation: ../../docs/ (requirements, components, design-notes,
decisions, open-points).

--------------------------------------------------------------------------------
1. WHAT WAS CORRECTED COMPARED TO THE ORIGINAL
--------------------------------------------------------------------------------
- V1 (strip supply): parametric value {VLED}, with .param VLED=24.
  To change the voltage, modify ONLY the .param and the LED load parameters
  (see section 3).
- V2 (ESP32 GPIO): PULSE(0 3.3 20u 10n 10n 50u 100u)
  GPIO low = LED ON, GPIO high = LED OFF (driver's inverted logic).
  Periods: LED on 0-20us and 70-120us, off 20-70us and 120-170us.
- R2 = R_G = 10k with pwr=0.25 (0805 1/4 W resistor, see docs/components.md).
- Semiconductor models replaced with real SPICE models (see section 2).
- Added the parametric LED strip load XLED (LEDSTRIP subcircuit).
- "X" prefixes added to XD1 (zener), XLED (load), XM1 (MOSFET): required
  because the models are subcircuits, not primitive elements.
- Transient analysis: .tran 0 200u 0 5n (max step 5 ns).
- Automatic .meas measurements added at the bottom of the schematic (see log).

--------------------------------------------------------------------------------
2. MODELS USED (files in the same folder)
--------------------------------------------------------------------------------
- IRLML0060.spi        IRLML0060TRPBF MOSFET, OFFICIAL Infineon model.
                       https://www.infineon.com/assets/row/public/documents/24/50/irlml0060trpbf.spi
                       3-pin subcircuit: 1=D, 2=G, 3=S.
- MMBT3904.spice.txt   NPN model DI_MMBT3904, Diodes Inc.
                       https://www.diodes.com/spice/download/2869/MMBT3904.spice.txt
                       WARNING: approximates the Nexperia PMBT3904,235 actually
                       used on the PCB (same 40 V / 200 mA class; the official
                       Nexperia model download was not accessible). BJT
                       switching times (especially storage time) may differ
                       from the real part: verify on hardware.
- MMBT5551.spice.txt   Previous NPN model (MMBT5551, Diodes Inc.), kept for
                       historical reference only. The MMBT5551LT1G is listed
                       as Obsolete by onsemi (see docs/decisions.md, ADR-003).
- BZT52C12.spice.txt   BZT52C12 zener, Diodes Inc. model.
                       https://www.diodes.com/spice/download/776/BZT52C12.spice.txt
                       WARNING: approximates the real zener (manufacturer not
                       verified). The clamp voltage depends on current:
                       at 24 V the zener current is ~1.2 mA, below the 5 mA
                       datasheet test current, so the real clamp must be
                       verified on the V-I curve of the actual component.
- LEDStrip.lib         Parametric LED strip load (see section 3).

--------------------------------------------------------------------------------
3. LED STRIP MODEL (LEDStrip.lib)
--------------------------------------------------------------------------------
LEDSTRIP(A, K) subcircuit with parameters:
  VF   = total forward voltage of a series string
  RDYN = overall dynamic resistance (die + segment resistances),
         referred to all segments in parallel
  RSER = wiring resistance (default 1u, negligible)
  LSER = wiring inductance (default 100n)
  ROFF = off-state resistance (default 1e9)

Behavior: piecewise-linear.
  above threshold:  I = (V - VF) / RDYN
  below threshold:  I = V / ROFF  (practically open)

Sizing formula from the real strip data:
  VF   = Nseries  * Vf_die
  RDYN = (Nseries * Rd_die + Rsegment) / Nparallel

ILLUSTRATIVE examples for a white channel (Vf_die = 3.2 V, Rd_die = 10 ohm);
these are NOT values measured on a real strip:

  VLED  Nseries  Rsegment  Npar  VF     RDYN   Iled approx
  5 V   1       80 ohm     100   3.2 V  0.9 ohm   2.0 A
 12 V   3       90 ohm      50   9.6 V  2.4 ohm   1.0 A
 24 V   6      180 ohm      25  19.2 V  9.6 ohm   0.5 A

For different colors (R, G, B) change Vf_die (e.g. red ~2.0-2.2 V,
green/blue ~3.0-3.4 V) and recalculate VF and RDYN.

TO CHANGE THE SUPPLY VOLTAGE in the simulation:
  1) modify the line  .param VLED=xx
  2) modify the XLED SpiceLine with the corresponding VF/RDYN pair
  (both lines are at the top of the schematic, TEXT area bottom left).

--------------------------------------------------------------------------------
4. AUTOMATIC MEASUREMENTS (.meas, results in Channel_0060.log)
--------------------------------------------------------------------------------
Steady-state measurement windows: ON = 80-115 us, OFF = 30-60 us.
- Iled_on / Iled_off : LED current = -I(V1)-I(R2)-I(R3)  (Kirchhoff's law
  at the supply node: LTspice does not allow measuring directly the current
  of a component inside a subcircuit with .meas)
- Vgate_on / Vgate_off : gate voltage V(N003)
- Ir2_on / Ir2_off : current in R_G (R2)
- ton_gate_4v5  : from the GPIO falling edge to the gate exceeding 4.5 V
- toff_gate_1v5 : from the GPIO rising edge to the gate falling below 1.5 V

Note: in the .meas TRIG/TARG the slopes RISE=1 / FALL=1 are EXPLICIT:
without them LTspice 26 skips the first crossing and measures the next one.

--------------------------------------------------------------------------------
5. RESULTS OBTAINED (LTspice 26.0.2, models as in section 2, NPN = DI_MMBT3904)
--------------------------------------------------------------------------------
Steady-state values and timings also computed by the Python script on the
.raw files (report_raw.py), which confirms the .meas:

                         5 V          12 V          24 V
  Iled_on                1.79 A       0.970 A       0.496 A
  Vgate_on               4.70 V       11.40 V       11.85 V
  Vdrain_on              189 mV       71 mV         36 mV
  I(R_G)_on              30 uA        60 uA         1.21 mA
  NPN storage (Vbe<0.6V) 0.43 us      0.58 us       0.73 us
  ton (Iled at 50%)      8.8 us       2.5 us        1.4 us
  ton (gate > 4.5 V)     15.4 us      3.3 us        1.8 us
  toff (Iled at 50%)     0.05 us      0.08 us       0.08 us
  toff (gate < 1.5 V)    0.06 us      0.09 us       0.09 us

Observations:
- at 24 V the zener clamp holds the gate at ~11.85 V with ~1.2 mA of zener
  current;
- with the previous NPN model (MMBT5551) the storage time was 3.1/3.3/3.9 us
  and dominated the turn-on; with the PMBT3904 model it drops to
  0.4-0.7 us (smaller die, less stored charge) — see docs/decisions.md ADR-003;
- at 5 V the gate rises toward only ~4.85 V through 10k: the charge is slow
  (ton ~9-15 us) and dominates over the transistor. This is an RC limit of
  the universal driver at low input voltage, not a transistor limit;
- turn-off is always fast (< 0.1 us) because the NPN actively discharges
  the gate.

Known model limitations:
- with ROFF=1e9 the off-state drain sits at ~5 V (balance between MOSFET
  leakage and LED load leakage) instead of rising toward VLED: the Miller
  charge at turn-on is therefore slightly underestimated. The effect is
  secondary because at 12/24 V the turn-on is fast anyway;
- the Diodes models of NPN and zener are not the exact components used on
  the PCB: use the results as an estimate, not as a verification.

--------------------------------------------------------------------------------
6. 2 kHz PWM SWEEP (sweep_pwm.py, NPN = DI_MMBT3904)
--------------------------------------------------------------------------------
500 us period, inverted logic (GPIO low = LED ON), average LED current
measured in the second period (steady state). Deff = Iavg / Iled_on at
steady state; err in percentage points (pp).

VLED  Dcmd%  Ton_cmd_us  Iavg_mA  Ipeak_mA  Deff%   err_pp
   5    1.0       5.0       0.0      11.5    0.00   -1.00   (almost off)
   5    2.0      10.0      12.0    1733.4    0.67   -1.33
   5    5.0      25.0      65.2    1796.8    3.65   -1.35
   5   10.0      50.0     154.4    1797.6    8.64   -1.36
   5   25.0     125.0     422.4    1797.6   23.63   -1.37
   5   50.0     250.0     868.4    1797.6   48.58   -1.42
   5   90.0     450.0    1581.4    1797.6   88.47   -1.53
  12    1.0       5.0       6.7     967.3    0.69   -0.31
  12    2.0      10.0      16.2     969.9    1.67   -0.33
  12    5.0      25.0      45.4     970.4    4.68   -0.32
  12   10.0      50.0      93.5     970.4    9.64   -0.36
  12   25.0     125.0     238.5     970.4   24.58   -0.42
  12   50.0     250.0     479.9     970.4   49.47   -0.53
  12   90.0     450.0     866.0     970.4   89.26   -0.74
  24    1.0       5.0       4.3     496.4    0.87   -0.13
  24    2.0      10.0       9.2     496.4    1.86   -0.14
  24    5.0      25.0      24.1     496.4    4.86   -0.14
  24   10.0      50.0      48.8     496.4    9.83   -0.17
  24   25.0     125.0     122.8     496.4   24.76   -0.24
  24   50.0     250.0     246.3     496.4   49.65   -0.35
  24   90.0     450.0     444.0     496.4   89.48   -0.52

Interpretation: the error is a constant offset in TIME equal to t_on,
not a percentage: the response is linear from ~5% duty upward.
- at 12/24 V the error is <= 0.5 pp and the output works already at 1% duty;
- at 5 V the ~1.4 pp offset remains and the region below ~2% duty is
  compressed: cause is the slow gate charge through R_G toward ~4.85 V
  (RC limit). Mitigation: firmware compensation (~8 us longer GPIO-low
  time) — see docs/design-notes.md and docs/open-points.md.

--------------------------------------------------------------------------------
7. FILES PRESENT (versioned sources; .raw/.log/.net/.db are git-ignored
   and regenerated locally by LTspice)
--------------------------------------------------------------------------------
  Channel_0060.asc        simulation schematic (24 V by default, NPN DI_MMBT3904)
  Channel.asc             ORIGINAL simulation schematic, unmodified
  IRLML0060.spi           official Infineon MOSFET model
  MMBT3904.spice.txt      Diodes NPN model (current, approximates PMBT3904)
  MMBT5551.spice.txt      previous NPN model, kept for reference
  BZT52C12.spice.txt      Diodes zener model (approximation)
  LEDStrip.lib            parametric LED strip load
  report_raw.py           automatic report: steady-state values + switching
                          times computed from the .raw waveforms (includes
                          the LTspice 26 .raw parser: UTF-16 header,
                          float32 values)
  sweep_pwm.py            2 kHz PWM sweep: for each voltage and duty cycle
                          runs LTspice and measures the effective average
                          current; restores the .asc at the end
================================================================================
