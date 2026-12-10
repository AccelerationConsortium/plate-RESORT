"""(run_stack.py: runs case_stack_<A|B>.inp with mesh_stack_v4_3.7.inp.) Usage: python run_tray.py [mesh size, default 2]. Run case_tray.inp in MAPDL batch with the RAM watchdog of base_225_fea/run_case.py."""
import subprocess, time, ctypes, os, shutil, glob, sys
C = sys.argv[1]
class MS(ctypes.Structure):
    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong)] + [(c, ctypes.c_ulonglong) for c in "abcde"]
def avail():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**20
exe = r"C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\MAPDL.exe"
here = os.path.dirname(os.path.abspath(__file__)); d = os.path.join(here, "run_stack_" + C); os.makedirs(d, exist_ok=True)
shutil.copy(os.path.join(here, "mesh_stack_v4_3.7.inp"), d)
shutil.copy(os.path.join(here, "case_stack_%s.inp" % C), d)
t0 = time.time()
while avail() < 1500:
    if time.time() - t0 > 1800: raise SystemExit("NOT RUN: under 1.5 GB free for 30 min")
    time.sleep(15)
print("free MB at start", int(avail()), flush=True)
lo = 1e9; t0 = time.time()
p = subprocess.Popen([exe, "-b", "-np", "2", "-m", "700", "-db", "200", "-i", "case_stack_%s.inp" % C, "-o", "out.txt", "-j", "stack"], cwd=d, creationflags=0x00004000)
while p.poll() is None:
    a = avail(); lo = min(lo, a)
    if a < 700:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); raise SystemExit("STOPPED by watchdog, free MB %d" % a)
    if time.time() - t0 > 1500:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); raise SystemExit("STOPPED: timeout")
    time.sleep(2)
subprocess.run(["taskkill", "/F", "/IM", "ansyscl.exe"], capture_output=True)
print("exit", p.returncode, "time", int(time.time() - t0), "s, lowest free MB", int(lo))
r = os.path.join(d, "result_stack_%s.txt" % C); print(open(r).read() if os.path.exists(r) else "no result file")
print("pngs", sorted(glob.glob(os.path.join(d, "*.png"))))
