#!/usr/bin/env python3
# 把整機記憶體用量撐到 TARGET_RATIO（Oracle Always Free 的 A1 在 7 天內 CPU、網路、記憶體都低於 20% 會被判定閒置）。
# 其他程式用得多時每輪退回一塊；可用記憶體不超過 HEADROOM_MIB 時不再佔用。範例 unit 設 OOMScoreAdjust=1000，記憶體不足時最先被砍。
# 日誌只在佔用量變動時寫，另每 HEARTBEAT_SECONDS 秒一行心跳。
import mmap
import os
import signal
import time

PAGE = mmap.PAGESIZE
TARGET_RATIO = float(os.getenv("TARGET_RATIO", "0.30"))
HEADROOM_MIB = int(os.getenv("HEADROOM_MIB", "1024"))
STEP_MIB = int(os.getenv("STEP_MIB", "128"))
INTERVAL = float(os.getenv("INTERVAL_SECONDS", "2"))
HEARTBEAT = float(os.getenv("HEARTBEAT_SECONDS", "600"))
STEP = STEP_MIB * 1024 * 1024
HEADROOM = HEADROOM_MIB * 1024 * 1024
chunks = []
running = True


def stop(_signum, _frame):
    global running
    running = False


def meminfo():
    values = {}
    with open("/proc/meminfo", encoding="ascii") as handle:
        for line in handle:
            key, value = line.split(":", 1)
            values[key] = int(value.split()[0]) * 1024
    return values["MemTotal"], values["MemAvailable"]


def reserve_one(size):
    block = mmap.mmap(-1, size, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
    for offset in range(0, size, PAGE):
        block[offset] = 1
    chunks.append(block)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)

logged_reserved = None
logged_at = 0.0
while running:
    total, available = meminfo()
    used = total - available
    target = int(total * TARGET_RATIO)

    if used < target - STEP and available > HEADROOM + STEP:
        reserve_one(min(STEP, target - used, available - HEADROOM))
    elif used > target + STEP and chunks:
        chunks.pop().close()

    reserved = sum(len(block) for block in chunks)
    now = time.monotonic()
    if reserved != logged_reserved or now - logged_at >= HEARTBEAT:
        print(
            f"used_mib={used // 1048576} target_mib={target // 1048576} "
            f"reserved_mib={reserved // 1048576} available_mib={available // 1048576}",
            flush=True,
        )
        logged_reserved, logged_at = reserved, now
    time.sleep(INTERVAL)

while chunks:
    chunks.pop().close()
