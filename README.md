# OS Lab: Scheduling and Memory Simulator

A small desktop learning tool for CPU scheduling and virtual-memory paging. It is built with Python's standard library and Tkinter, so there are no third-party packages to install.

## Run

On Windows, open PowerShell in this folder and run:

```powershell
python main.py
```

If your computer uses the Python launcher instead, run `py main.py`.

## Try the demo

The app opens with a sample workload already loaded. Press **Run simulation** to see the CPU timeline, process timing metrics, and the page trace. Change the scheduler, page replacement method, or number of frames and run it again to compare the results.

You can also add your own processes. Enter an arrival time, CPU burst, and one page reference for every CPU tick in that process's burst. For example, a burst of four can use the page sequence `1, 2, 1, 3`.

## Included topics

- FCFS, non-preemptive SJF, and Round Robin scheduling.
- FIFO and LRU page replacement.
- A CPU timeline, waiting and turnaround times, frame-by-frame page trace, and page-fault count.
- A combined run where the scheduler determines the order of memory references.

## Files

- `main.py` builds the desktop interface and handles user input.
- `simulator.py` contains the scheduling and page-replacement algorithms.
