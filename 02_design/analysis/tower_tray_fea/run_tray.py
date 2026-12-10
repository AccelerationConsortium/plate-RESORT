"""Usage: python run_tray.py [mesh size, default 2]. Run case_tray.inp in MAPDL batch with the RAM watchdog of base_225_fea/run_case.py."""
import subprocess, time, ctypes, os, shutil, glob, sys
H = sys.argv[1] if len(sys.argv) > 1 else "2"
class MS(ctypes.Structure):
    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong)] + [(c, ctypes.c_ulonglong) for c in "abcde"]
def avail():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**20
exe = r"C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\MAPDL.exe"
here = os.path.dirname(os.path.abspath(__file__)); d = os.path.join(here, "run_tray"); os.makedirs(d, exist_ok=True)
shutil.copy(os.path.join(here, "mesh_tray_%s.inp" % H), d)
open(os.path.join(d, "case_tray.inp"), "w").write(open(os.path.join(here, "case_tray.inp")).read().replace("mesh_tray_%s", "mesh_tray_" + H))
t0 = time.time()
while avail() < 1500:
    if time.time() - t0 > 1800: raise SystemExit("NOT RUN: under 1.5 GB free for 30 min")
    time.sleep(15)
print("free MB at start", int(avail()), flush=True)
lo = 1e9; t0 = time.time()
p = subprocess.Popen([exe, "-b", "-np", "2", "-m", "600", "-db", "200", "-i", "case_tray.inp", "-o", "out.txt", "-j", "tray"], cwd=d, creationflags=0x00004000)
while p.poll() is None:
    a = avail(); lo = min(lo, a)
    if a < 700:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); raise SystemExit("STOPPED by watchdog, free MB %d" % a)
    if time.time() - t0 > 1200:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); raise SystemExit("STOPPED: timeout")
    time.sleep(2)
subprocess.run(["taskkill", "/F", "/IM", "ansyscl.exe"], capture_output=True)
print("exit", p.returncode, "time", int(time.time() - t0), "s, lowest free MB", int(lo))
r = os.path.join(d, "result_tray.txt"); print(open(r).read() if os.path.exists(r) else "no result file")
print("pngs", sorted(glob.glob(os.path.join(d, "*.png"))))
