import struct, bisect, sys, os

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Channel_0060.raw")

def load(path=RAW):
    data = open(path, "rb").read()
    marker = "Binary:".encode("utf-16-le")
    idx = data.find(marker)
    hdr = data[:idx].decode("utf-16-le", errors="replace")
    start = idx + len(marker) + 2
    npts = nvars = None
    varnames = []
    in_vars = False
    for ln in hdr.splitlines():
        if ln.startswith("No. Points:"):
            npts = int(ln.split(":")[1])
        elif ln.startswith("No. Variables:"):
            nvars = int(ln.split(":")[1])
        elif ln.startswith("Variables:"):
            in_vars = True
        elif in_vars:
            p = ln.split()
            if len(p) >= 3 and p[0].isdigit():
                varnames.append(p[1])
    rec_bytes = 8 + 4 * (nvars - 1)
    assert (len(data) - start) == rec_bytes * npts
    time = []
    series = {n: [] for n in varnames if n != "time"}
    for i in range(npts):
        off = start + i * rec_bytes
        time.append(struct.unpack_from("<d", data, off)[0])
        for j, n in enumerate(varnames[1:]):
            series[n].append(struct.unpack_from("<f", data, off + 8 + 4 * j)[0])
    return time, series

def avg(time, s, t0, t1):
    i0 = bisect.bisect_left(time, t0)
    i1 = bisect.bisect_right(time, t1)
    seg = s[i0:i1]
    return sum(seg) / len(seg) if seg else float("nan")

def crossing(time, s, level, t_from, direction):
    i0 = bisect.bisect_left(time, t_from)
    for i in range(max(i0, 1), len(time)):
        a, b = s[i - 1], s[i]
        if direction == "rise" and a < level <= b:
            return time[i - 1] + (level - a) / (b - a) * (time[i] - time[i - 1])
        if direction == "fall" and a > level >= b:
            return time[i - 1] + (a - level) / (a - b) * (time[i] - time[i - 1])
    return None

def report(path=RAW, label=""):
    time, S = load(path)
    n = len(time)
    iled = [-S["I(V1)"][i] - S["I(R2)"][i] - S["I(R3)"][i] for i in range(n)]
    vg = S["V(n003)"]; vd = S["V(n002)"]; vgpio = S["V(n004)"]; vb = S["V(n005)"]

    ON0, ON1 = 80e-6, 115e-6
    OFF0, OFF1 = 30e-6, 60e-6
    Iled_on = avg(time, iled, ON0, ON1)
    Iled_off = avg(time, iled, OFF0, OFF1)
    Vg_on = avg(time, vg, ON0, ON1)
    Vg_off = avg(time, vg, OFF0, OFF1)
    Vd_on = avg(time, vd, ON0, ON1)
    Ir2_on = avg(time, S["I(R2)"], ON0, ON1)
    Ir2_off = avg(time, S["I(R2)"], OFF0, OFF1)

    # GPIO edges: first rise at 20us (LED off), first fall at 70us (LED on)
    t_gpio_rise = crossing(time, vgpio, 1.65, 0, "rise")
    t_gpio_fall = crossing(time, vgpio, 1.65, 0, "fall")

    # gate timings
    t_g05 = crossing(time, vg, 0.5, t_gpio_fall, "rise")
    t_g45 = crossing(time, vg, 4.5, t_gpio_fall, "rise")
    t_g15f = crossing(time, vg, 1.5, t_gpio_rise, "fall")
    # LED current timings (50% of on value)
    half = Iled_on / 2.0
    t_i50on = crossing(time, iled, half, t_gpio_fall, "rise")
    t_i50off = crossing(time, iled, half, t_gpio_rise, "fall")
    # NPN base out of saturation (Vbe < 0.6 V) after GPIO fall
    t_b06 = crossing(time, vb, 0.6, t_gpio_fall, "fall")

    us = lambda t: "  n.a. " if t is None else f"{t*1e6:7.3f}"
    print(f"=== {label} ===")
    print(f"Iled_on  = {Iled_on*1e3:8.1f} mA   Iled_off = {Iled_off*1e6:8.3f} uA")
    print(f"Vgate_on = {Vg_on:8.3f} V    Vgate_off= {Vg_off*1e3:8.1f} mV")
    print(f"Vdrain_on= {Vd_on*1e3:8.1f} mV")
    print(f"I(R2)_on = {Ir2_on*1e3:8.3f} mA   I(R2)_off= {Ir2_off*1e3:8.3f} mA")
    print(f"GPIO rise (LED off) at {t_gpio_rise*1e6:.3f} us, fall (LED on) at {t_gpio_fall*1e6:.3f} us")
    print(f"ton: gate>0.5V  at +{us(t_g05 and t_g05 - t_gpio_fall)} us")
    print(f"ton: gate>4.5V  at +{us(t_g45 and t_g45 - t_gpio_fall)} us")
    print(f"ton: Iled>50%   at +{us(t_i50on and t_i50on - t_gpio_fall)} us")
    print(f"    NPN base <0.6V at +{us(t_b06 and t_b06 - t_gpio_fall)} us (storage delay)")
    print(f"toff: gate<1.5V at +{us(t_g15f and t_g15f - t_gpio_rise)} us")
    print(f"toff: Iled<50%  at +{us(t_i50off and t_i50off - t_gpio_rise)} us")
    print()
    return dict(Iled_on=Iled_on, Vg_on=Vg_on, Vd_on=Vd_on,
                ton_g45=None if t_g45 is None else t_g45 - t_gpio_fall,
                ton_i50=None if t_i50on is None else t_i50on - t_gpio_fall,
                toff_g15=None if t_g15f is None else t_g15f - t_gpio_rise,
                toff_i50=None if t_i50off is None else t_i50off - t_gpio_rise,
                t_b06=None if t_b06 is None else t_b06 - t_gpio_fall)

if __name__ == "__main__":
    report(sys.argv[1] if len(sys.argv) > 1 else RAW,
           sys.argv[2] if len(sys.argv) > 2 else "Channel_0060")
