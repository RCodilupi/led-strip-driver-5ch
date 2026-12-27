"""
2 kHz PWM sweep (500 us period) for the universal Channel_0060 driver.
For each voltage (5/12/24 V) and commanded duty cycle, modifies Channel_0060.asc,
runs LTspice in batch mode, reads the .raw file and measures the average LED
current in the second period (steady state). At the end restores the original
.asc and re-runs.

Logic: GPIO low = LED ON.  PULSE(0 3.3 TD TR TF PW PER) with TD=1us:
GPIO low time per period = PER - PW  ->  PW = (1-D)*PER.
"""
import subprocess, re, os, sys
import report_raw as R

SIM = os.path.dirname(os.path.abspath(__file__))
ASC = os.path.join(SIM, "Channel_0060.asc")
RAW = os.path.join(SIM, "Channel_0060.raw")
# LTspice executable: set the LTSPICE_EXE environment variable to override,
# or edit the default below to match your installation.
EXE = os.environ.get("LTSPICE_EXE", os.path.join(os.path.expanduser("~"), "AppData", "Local", "Programs", "ADI", "LTspice", "LTspice.exe"))

PER = 500e-6          # 2 kHz
TD = 1e-6
TRAN_END = 1010e-6    # two periods + margin
ANA0, ANA1 = 500e-6, 1000e-6   # second period = steady state

# VLED: (VF, RDYN, reference Iled_on at steady state, from the 100 us sim)
VOLTS = {
    5:  (3.2, 0.9, 1.7875),
    12: (9.6, 2.4, 0.9702),
    24: (19.2, 9.6, 0.4962),
}
DUTIES = [0.01, 0.02, 0.05, 0.10, 0.25, 0.50, 0.90]

def fmt_us(x):
    # formats microseconds for LTspice
    return f"{x*1e6:g}u"

def build_asc(orig, vled, vf, rdyn, duty):
    txt = orig
    pw = (1.0 - duty) * PER
    pulse = f"PULSE(0 3.3 {fmt_us(TD)} 10n 10n {fmt_us(pw)} {fmt_us(PER)})"
    # V2 value (line after SYMATTR InstName V2)
    txt = re.sub(r"(SYMATTR InstName V2\r?\nSYMATTR Value )[^\r\n]+",
                 lambda m: m.group(1) + pulse, txt)
    txt = re.sub(r"!\.param VLED=\d+", f"!.param VLED={vled}", txt)
    txt = re.sub(r"PARAMS: VF=[\d.]+ RDYN=[\d.]+",
                 f"PARAMS: VF={vf} RDYN={rdyn}", txt)
    txt = re.sub(r"!\.tran [^\r\n]+", f"!.tran 0 {fmt_us(TRAN_END)} 0 20n", txt)
    # remove the .meas statements (windows tuned to the old pulse, they could abort)
    txt = "\n".join(ln for ln in txt.split("\n") if "!.meas" not in ln)
    return txt

def run_ltspice():
    r = subprocess.run([EXE, "-b", ASC], cwd=SIM,
                       capture_output=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(f"LTspice rc={r.returncode}: {r.stdout} {r.stderr}")

def analyze(ion_ref):
    time, S = R.load(RAW)
    n = len(time)
    iled = [-S["I(V1)"][i] - S["I(R2)"][i] - S["I(R3)"][i] for i in range(n)]
    i0 = R.bisect.bisect_left(time, ANA0)
    i1 = R.bisect.bisect_right(time, ANA1)
    seg = iled[i0:i1]
    iavg = sum(seg) / len(seg)
    ipeak = max(seg)
    return iavg, ipeak, iavg / ion_ref

def main():
    orig = open(ASC, "r", newline="").read()
    results = []
    try:
        for vled, (vf, rdyn, ion_ref) in VOLTS.items():
            for d in DUTIES:
                open(ASC, "w", newline="").write(build_asc(orig, vled, vf, rdyn, d))
                run_ltspice()
                iavg, ipeak, deff = analyze(ion_ref)
                results.append((vled, d, iavg, ipeak, deff))
                print(f"VLED={vled:2d}  D={d*100:5.1f}%  "
                      f"Iavg={iavg*1e3:8.1f} mA  Ipeak={ipeak*1e3:8.1f} mA  "
                      f"Deff={deff*100:6.2f}%", flush=True)
    finally:
        open(ASC, "w", newline="").write(orig)
        run_ltspice()   # regenerate .raw/.log consistent with the original .asc

    print()
    print("SUMMARY - PWM 2 kHz (500 us period)")
    print("VLED  Dcmd%  Ton_cmd_us  Iavg_mA  Ipeak_mA  Deff%  err_pp")
    for vled, d, iavg, ipeak, deff in results:
        print(f"{vled:4d}  {d*100:5.1f}  {d*PER*1e6:9.1f}  "
              f"{iavg*1e3:8.1f}  {ipeak*1e3:9.1f}  {deff*100:6.2f}  "
              f"{(deff-d)*100:+6.2f}")

if __name__ == "__main__":
    main()
