"""Scheduling and page-replacement logic for the OS simulator."""

from collections import deque
from dataclasses import dataclass


@dataclass
class Process:
    pid: int
    arrival: int
    burst: int
    pages: list[int]


def schedule(processes: list[Process], algorithm: str, quantum: int = 2):
    """Return (timeline, results) for FCFS, SJF, or Round Robin."""
    jobs = [
        {"pid": p.pid, "arrival": p.arrival, "burst": p.burst,
         "remaining": p.burst, "finish": None}
        for p in sorted(processes, key=lambda item: (item.arrival, item.pid))
    ]
    ready = deque()
    timeline = []
    clock = 0
    next_job = 0
    completed = 0

    while completed < len(jobs):
        while next_job < len(jobs) and jobs[next_job]["arrival"] <= clock:
            ready.append(jobs[next_job])
            next_job += 1

        if not ready:
            next_arrival = jobs[next_job]["arrival"]
            timeline.append((None, clock, next_arrival))
            clock = next_arrival
            continue

        if algorithm == "SJF":
            job = min(ready, key=lambda item: (item["burst"], item["arrival"], item["pid"]))
            ready.remove(job)
            duration = job["remaining"]
        else:
            job = ready.popleft()
            duration = min(quantum, job["remaining"]) if algorithm == "Round Robin" else job["remaining"]

        start = clock
        clock += duration
        job["remaining"] -= duration
        timeline.append((job["pid"], start, clock))

        while next_job < len(jobs) and jobs[next_job]["arrival"] <= clock:
            ready.append(jobs[next_job])
            next_job += 1

        if job["remaining"] == 0:
            job["finish"] = clock
            completed += 1
        elif algorithm == "Round Robin":
            ready.append(job)

    return timeline, jobs


def replace_pages(references: list[int], frame_count: int, algorithm: str):
    """Return a row for each reference and the total number of page faults."""
    frames = [None] * frame_count
    fifo_order = []
    last_used = {}
    rows = []
    faults = 0

    for time, page in enumerate(references):
        if page in frames:
            result = "Hit"
        else:
            faults += 1
            result = "Fault"
            if None in frames:
                slot = frames.index(None)
            elif algorithm == "FIFO":
                victim = fifo_order.pop(0)
                slot = frames.index(victim)
                del last_used[victim]
            else:
                victim = min(frames, key=lambda value: last_used[value])
                slot = frames.index(victim)
                del last_used[victim]
            frames[slot] = page
            fifo_order.append(page)

        last_used[page] = time
        rows.append((page, frames.copy(), result))

    return rows, faults
