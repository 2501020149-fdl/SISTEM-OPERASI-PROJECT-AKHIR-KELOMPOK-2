import time
import multiprocessing

def cpu_load(duration):
    end = time.time() + duration
    while time.time() < end:
        _ = 99999 * 99999

if __name__ == "__main__":
    durasi = 15
    print(f"[TEST] Memulai simulasi beban CPU selama {durasi} detik...")
    procs = [multiprocessing.Process(target=cpu_load, args=(durasi,)) for _ in range(2)]
    for p in procs: p.start()
    for p in procs: p.join()
    print("[TEST] Simulasi beban CPU selesai.")
