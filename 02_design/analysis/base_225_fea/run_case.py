"""Run MAPDL cases one at a time, serial-ish (-np 2), below-normal priority, with a RAM watchdog.
Usage: python run_case.py r1s0_m1.5 r0s1_m1.5 ...   Waits (up to 60 min) for 3 GB free before each launch;
stops only MAPDL if free RAM falls below 700 MB, then waits and retries (3 tries)."""
import subprocess, sys, time, ctypes, os, shutil
class MS(ctypes.Structure):
    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong)] + \
               [(c, ctypes.c_ulonglong) for c in "abcde"]
def avail():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**20
exe = r"C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\MAPDL.exe"
def run(tag):
    t0 = time.time()
    while avail() < 3000:
        if time.time() - t0 > 3600: print(tag, "NOT RUN: under 3 GB free for 60 min"); return "wait"
        time.sleep(15)
    d = "run_" + tag; os.makedirs(d, exist_ok=True)
    base = tag.replace("plot_", "")
    mesh = "mesh_%s_%s.inp" % ("v2ring" if base.startswith("v2g") else "v2ribs" if base.startswith("v2r") else "v2" if base.startswith("v2") else ("ribs" if base.startswith("r1") else "noribs"), base.split("_m")[1])
    shutil.copy(mesh, d); shutil.copy("case_%s.inp" % tag, d)
    lo = 1e9; t0 = time.time()
    p = subprocess.Popen([exe, "-b", "-np", "2", "-m", "1000", "-db", "300", "-i", "case_%s.inp" % tag, "-o", "out.txt", "-j", tag],
                         cwd=d, creationflags=0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS
    while p.poll() is None:
        a = avail(); lo = min(lo, a)
        if a < 700:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            print(tag, "STOPPED by watchdog: free RAM", int(a), "MB", flush=True); return "stopped"
        if time.time() - t0 > 1500:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            print(tag, "STOPPED: timeout"); return "timeout"
        time.sleep(2)
    print(tag, "exit", p.returncode, "time", int(time.time() - t0), "s, lowest free MB", int(lo))
    r = os.path.join(d, "result_%s.txt" % tag)
    print(open(r).read() if os.path.exists(r) else "no result file", flush=True)
    return "ok"
for tag in sys.argv[1:]:
    for attempt in range(3):
        st = run(tag)
        if st == "ok" or st == "timeout": break
        subprocess.run(["taskkill", "/F", "/IM", "ansyscl.exe"], capture_output=True)
        time.sleep(60)
