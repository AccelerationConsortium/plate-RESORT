import subprocess, sys, time, ctypes, os
class MS(ctypes.Structure):
    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong),
                ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong), ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
def avail():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**20
exe = r"C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\MAPDL.exe"
lo = 1e9
for tag in sys.argv[1:]:
    d = "run_" + tag; os.makedirs(d, exist_ok=True)
    import shutil; shutil.copy("mesh.inp", d); shutil.copy("case_%s.inp" % tag, d)
    t0 = time.time()
    p = subprocess.Popen([exe, "-b", "-np", "2", "-m", "1500", "-db", "300", "-i", "case_%s.inp" % tag, "-o", "out.txt", "-j", tag],
                         cwd=d, creationflags=0x00004000)  # below-normal priority
    while p.poll() is None:
        a = avail(); lo = min(lo, a)
        if a < 600:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            print(tag, "KILLED: free memory", int(a), "MB"); sys.exit(1)
        if time.time() - t0 > 1500:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            print(tag, "KILLED: timeout"); sys.exit(1)
        time.sleep(2)
    print(tag, "exit", p.returncode, "time", int(time.time() - t0), "s, lowest free MB", int(lo))
    r = os.path.join(d, "result_%s.txt" % tag)
    print(open(r).read() if os.path.exists(r) else "no result file")
