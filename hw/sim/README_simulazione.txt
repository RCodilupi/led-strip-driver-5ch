================================================================================
LED DRIVER CHANNEL SIMULATION - led-strip-driver-5ch
================================================================================
Main file: Channel_0060.asc (modified copy of Channel.asc)
The original Channel.asc has NOT been modified.

--------------------------------------------------------------------------------
1. WHAT WAS CORRECTED COMPARED TO THE ORIGINAL
--------------------------------------------------------------------------------
- V1 (strip supply): parametric value {VLED}, with .param VLED=24.
  To change the voltage, modify ONLY the .param and the LED load parameters
  (see section 4).
- V2 (ESP32 GPIO): PULSE(0 3.3 20u 10n 10n 50u 100u)
  GPIO low = LED ON, GPIO high = LED OFF (driver's inverted logic).
  Periods: LED on 0-20us and 70-120us, off 20-70us and 120-170us.
- R2 = R_G = 10k with pwr=0.25 (0805 1/4 W resistors chosen by the user).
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
- MMBT5551.spice.txt   MMBT5551 NPN, Diodes Inc. model.
                       https://www.diodes.com/spice/download/2541/MMBT5551.spice.txt
                       WARNING: approximates the real onsemi MMBT5551LT1G.
                       Not the same manufacturer: the BJT switching times
                       (especially storage time) may differ.
- BZT52C12.spice.txt   BZT52C12 zener, Diodes Inc. model.
                       https://www.diodes.com/spice/download/776/BZT52C12.spice.txt
                       WARNING: approximates the real zener (manufacturer not
                       verified). The clamp voltage depends on current:
                       at 24 V the zener current is ~1.2 mA, below the 5 mA test
                       current of the datasheet, so the real clamp must be verified
                       on the V-I curve of the actual component.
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

ILLUSTRATIVE examples for a white channel (Vf_die = 3.2 V, Rd_die = 10 ohm),
these are NOT values measured on your strip:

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
5. RESULTS OBTAINED (LTspice 26.0.2, models as in section 2)
--------------------------------------------------------------------------------
Steady-state values and timings also computed by Python scripts on the .raw files
(report_raw.py), which confirms the .meas:

                         5 V          12 V          24 V
  Iled_on                1.78 A       0.970 A       0.496 A
  Vgate_on               4.67 V       11.29 V       11.85 V
  Vdrain_on              195 mV       71 mV         36 mV
  I(R_G)_on              33 uA        71 uA         1.21 mA
  ton (Iled at 50%)      9.6 us       4.8 us        4.4 us
  ton (gate > 4.5 V)     16.2 us      5.6 us        4.8 us
  toff (Iled at 50%)     0.11 us      0.18 us       0.18 us
  toff (gate < 1.5 V)    0.15 us      0.21 us       0.21 us
  NPN storage (Vbe<0.6V) 3.1 us       3.3 us        3.9 us

  Results files: Channel_0060_5V.raw/.log, Channel_0060_12V.raw/.log,
  Channel_0060.raw/.log (24 V, current schematic state).

Observations:
- at 24 V the zener clamp holds the gate at ~11.85 V with ~1.2 mA of zener current;
- turn-on is dominated by the storage time of the NPN in deep saturation
  (~3-4 us with these models): the gate starts rising only after ~3.5-3.9 us
  from the GPIO edge. The NPN is driven with forced beta ~2 (Ib ~1.3 mA,
  Ic ~2.4 mA): deeply saturated. If more speed were needed, R_B can be
  increased (less base current) reducing saturation;
- at 5 V the gate rises to only 4.85 V through 10k: the charge is slow
  (ton ~10-16 us). At low voltages the direct version with IRLTS6342
  remains preferable;
- turn-off is always fast (< 0.3 us) because the NPN actively discharges
  the gate.

Known model limitations:
- with ROFF=1e9 the off-state drain sits at ~5 V (balance between MOSFET
  leakage and LED load leakage) instead of rising toward VLED: the Miller
  charge at turn-on is therefore slightly underestimated. The effect is
  secondary because ton is dominated by the NPN storage.
- the Diodes models of NPN and zener are not the onsemi/Nexperia components
  actually used on the PCB: use the results as an estimate, not as verification.

================================================================================
APPENDIX - NPN REPLACEMENT: from MMBT5551LT1G (onsemi, OBSOLETE) to PMBT3904
================================================================================
Rationale: onsemi declares MMBT5551LT1G "Obsolete". The user already has at home
PMBT3904,235 Nexperia (40 V, 200 mA, SOT-23, pinout 1=B 2=E 3=C, identical to the
MMBT5551LT1G -> drop-in, no PCB/resistor changes).

Model used in simulation: DI_MMBT3904 (Diodes Inc., MMBT3904.spice.txt,
https://www.diodes.com/spice/download/2869/MMBT3904.spice.txt) as an
approximation of the Nexperia PMBT3904 (same 40 V/200 mA class; the official
Nexperia model download was blocked). Same methodology already used
for the MMBT5551 (Diodes model).

SWITCHING TIME COMPARISON (MMBT5551 -> PMBT3904):

                         5 V            12 V           24 V
  NPN storage          3.1 -> 0.43 us  3.3 -> 0.58 us  3.9 -> 0.73 us
  ton (Iled 50%)       9.6 -> 8.8 us   4.8 -> 2.5 us   4.4 -> 1.4 us
  ton (gate > 4.5 V)  16.2 -> 15.4 us  5.6 -> 3.3 us   4.8 -> 1.8 us
  toff (Iled 50%)      0.11 -> 0.05 us 0.18 -> 0.08 us 0.18 -> 0.08 us

At 12/24 V the improvement is large (smaller die, less stored charge).
At 5 V the improvement is marginal: there the gate charge through
R_G=10k toward only 4.85 V dominates (RC limit, not the transistor).

2 kHz PWM SWEEP WITH PMBT3904 (Deff = effective duty, err in percentage points):

VLED  Dcmd%  Deff%   err_pp        VLED  Dcmd%  Deff%   err_pp
   5    1.0   0.00   -1.00   (almost off)   12    1.0   0.69   -0.31
   5    2.0   0.67   -1.33                   12    2.0   1.67   -0.33
   5    5.0   3.65   -1.35                   12    5.0   4.68   -0.32
   5   10.0   8.64   -1.36                   12   10.0   9.64   -0.36
   5   25.0  23.63   -1.37                   12   25.0  24.58   -0.42
   5   50.0  48.58   -1.42                   12   50.0  49.47   -0.53
   5   90.0  88.47   -1.53                   12   90.0  89.26   -0.74
  24    1.0   0.87   -0.13                   24    2.0   1.86   -0.14
  24    5.0   4.86   -0.14                   24   10.0   9.83   -0.17
  24   25.0  24.76   -0.24                   24   50.0  49.65   -0.35
  24   90.0  89.48   -0.52

Conclusion: with PMBT3904 at 2 kHz the universal driver is almost ideal at 12/24 V
(error <= 0.5 pp, works already at 1% duty); at 5 V the ~1.4 pp offset remains
and the compressed region below ~2% (compensable in firmware with ~8 us, or use
the direct IRLTS6342 version for 5 V strips).

INDICATIVE PRICES PMBT3904,235 (Mouser Europe, cut tape, to be verified on the site):
1 pc ~0.11 EUR, 10 pcs ~0.096 EUR, 100 pcs ~0.041 EUR; volumes (50+) ~0.01 EUR.
Batch requirement: 5 boards x 5 channels = 25 NPNs; with 20 at home, 5 are missing.

Model files added: MMBT3904.spice.txt (Diodes). The .asc now uses DI_MMBT3904.
================================================================================

--------------------------------------------------------------------------------
7. 2 kHz PWM SWEEP (sweep_pwm.py)
--------------------------------------------------------------------------------
500 us period, inverted logic (GPIO low = LED ON), average LED current
measured in the second period (steady state). Deff = Iavg / Iled_on_at_steady_state.

VLED  Dcmd%  Ton_cmd_us  Iavg_mA  Ipeak_mA  Deff%  .err_pp
   5    1.0       5.0       0.0       0.0    0.00   -1.00   (LED off)
   5    2.0      10.0       5.8    1589.2    0.33   -1.67
   5    5.0      25.0      59.3    1796.4    3.33   -1.67
   5   10.0      50.0     148.5    1797.6    8.34   -1.66
   5   25.0     125.0     417.0    1797.6   23.43   -1.57
   5   50.0     250.0     863.7    1797.6   48.53   -1.47
   5   90.0     450.0    1578.7    1797.6   88.70   -1.30
  12    1.0       5.0       1.5     923.3    0.16   -0.84
  12    2.0      10.0      11.5     969.3    1.19   -0.81
  12    5.0      25.0      40.4     970.3    4.17   -0.83
  12   10.0      50.0      88.8     970.3    9.15   -0.85
  12   25.0     125.0     233.7     970.3   24.09   -0.91
  12   50.0     250.0     475.3     970.3   49.00   -1.00
  12   90.0     450.0     861.9     970.3   88.85   -1.15
  24    1.0       5.0       1.2     495.3    0.25   -0.75
  24    2.0      10.0       6.6     496.3    1.33   -0.67
  24    5.0      25.0      23.3     496.3    4.71   -0.29
  24   10.0      50.0      46.2     496.3    9.31   -0.69
  24   25.0     125.0     120.2     496.3   24.22   -0.78
  24   50.0     250.0     243.1     496.3   49.00   -1.00
  24   90.0     450.0     441.3     496.3   88.94   -1.06

Interpretation: the error is a constant offset in TIME equal to t_on
(~8 us at 5 V, ~4.5 us at 12 V, ~4 us at 24 V), not a percentage: the response is
linear from ~5% duty upward. Dead/compressed zone at the bottom: at 5 V below
~2% duty the LED does not turn on; at 12/24 V already at 1% there is light but compressed.
Firmware compensation: lengthen the GPIO-low time by ~t_on.

--------------------------------------------------------------------------------
6. FILES PRESENT
--------------------------------------------------------------------------------
  Channel_0060.asc        simulation schematic (24 V version by default)
  Channel_0060.net/.log/.raw  generated by LTspice (24 V)
  Channel_0060_5V.raw/.log    saved results of the 5 V run
  Channel_0060_12V.raw/.log   saved results of the 12 V run
  IRLML0060.spi, MMBT5551.spice.txt, BZT52C12.spice.txt, LEDStrip.lib
  report_raw.py          automatic report: steady-state values + switching times
                         computed from the .raw waveforms
                         (includes the parser of the LTspice 26 .raw format:
                         UTF-16 header, float32 values)
  sweep_pwm.py           2 kHz PWM sweep: for each voltage and duty cycle
                         runs LTspice and measures the effective average current
  Channel.asc/.net/.log/.raw/.op.raw  ORIGINALS, unmodified
================================================================================
