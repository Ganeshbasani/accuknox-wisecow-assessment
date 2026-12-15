#!/usr/bin/env python3

import os
import shutil
import time

CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 80
PROCESS_THRESHOLD = 1000


def read_cpu():
    with open("/proc/stat", "r") as file:
        values = list(map(int, file.readline().split()[1:]))

    total = sum(values[:8])
    idle = values[3] + values[4]
    return total, idle


def check_cpu():
    total1, idle1 = read_cpu()
    time.sleep(1)
    total2, idle2 = read_cpu()

    total_difference = total2 - total1
    idle_difference = idle2 - idle1

    if total_difference == 0:
        return 0.0

    return (1 - idle_difference / total_difference) * 100


def check_memory():
    values = {}

    with open("/proc/meminfo", "r") as file:
        for line in file:
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                values[parts[0].rstrip(":")] = int(parts[1])

    total = values["MemTotal"]
    available = values["MemAvailable"]
    return (total - available) / total * 100


def check_disk():
    usage = shutil.disk_usage("/")
    return usage.used / usage.total * 100


def check_processes():
    return sum(name.isdigit() for name in os.listdir("/proc"))


def report(name, value, threshold, unit=""):
    status = "ALERT" if value > threshold else "OK"
    print(f"{status}: {name}: {value:.1f}{unit} (threshold: {threshold}{unit})")


if __name__ == "__main__":
    print("=== Linux System Health Report ===")
    report("CPU", check_cpu(), CPU_THRESHOLD, "%")
    report("Memory", check_memory(), MEMORY_THRESHOLD, "%")
    report("Disk", check_disk(), DISK_THRESHOLD, "%")
    report("Processes", check_processes(), PROCESS_THRESHOLD)
