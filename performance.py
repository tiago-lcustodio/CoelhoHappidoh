"""Diagnóstico local opcional: tempo entre frames e memória residente do processo."""
import os
import time
from collections import deque


def resident_mib():
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            class Counters(ctypes.Structure):
                _fields_ = [("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)] + [
                    (name,ctypes.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize",
                        "QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage",
                        "QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]
            data=Counters()
            data.cb=ctypes.sizeof(data)
            kernel=ctypes.windll.kernel32
            kernel.GetCurrentProcess.restype=wintypes.HANDLE
            get=ctypes.windll.psapi.GetProcessMemoryInfo
            get.argtypes=(wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD)
            get.restype=wintypes.BOOL
            if get(kernel.GetCurrentProcess(),ctypes.byref(data),data.cb):
                return data.WorkingSetSize/1048576
        elif os.path.exists("/proc/self/statm"):
            with open("/proc/self/statm",encoding="ascii") as f:
                return int(f.read().split()[1])*os.sysconf("SC_PAGE_SIZE")/1048576
    except (OSError,ValueError,AttributeError,IndexError):
        pass
    return None


class Performance:
    def __init__(self):
        self.enabled=False
        self.samples=deque(maxlen=720)
        self.ram=None
        self.ram_peak=None
        self.next_ram=0

    def toggle(self):
        self.enabled=not self.enabled
        self.samples.clear()
        self.next_ram=0
        self.ram=self.ram_peak=None

    def record(self,ms,now=None):
        if not self.enabled:return
        now=time.monotonic() if now is None else now
        self.samples.append((now,ms))
        while self.samples and self.samples[0][0]<now-10:
            self.samples.popleft()
        if now>=self.next_ram:
            self.ram=resident_mib()
            if self.ram is not None:
                self.ram_peak=max(self.ram,self.ram_peak or 0)
            self.next_ram=now+1

    def label(self):
        ms=self.samples[-1][1] if self.samples else 0
        peak=max((v for _,v in self.samples),default=0)
        ram=(f"{self.ram:.0f} MiB (máx. observado {self.ram_peak:.0f})"
             if self.ram is not None else "indisponível")
        slow=sum(v>33 for _,v in self.samples)
        return f"F3 • RAM jogo: {ram} • quadro {ms:.0f} ms • pico 10 s: {peak:.0f} ms • >33ms: {slow}"
