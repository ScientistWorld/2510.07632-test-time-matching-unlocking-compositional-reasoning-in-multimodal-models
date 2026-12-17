#!/usr/bin/env python3
"""Run shell commands from a file on all visible GPUs (one command per GPU at a time).

Each worker exports TTM_CUDA_DEVICE=<index> (an index into the devices the
scheduler exposed; CUDA_VISIBLE_DEVICES is never touched). Commands are
taken in file order. Logs go to LOGDIR/<line>.log; a summary line per command
is printed with its return code and duration.

Usage: queue_runner.py COMMANDS_FILE LOGDIR
"""

from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path


def n_gpus() -> int:
    try:
        import torch
        return max(1, torch.cuda.device_count())
    except Exception:
        return 1


def main() -> None:
    cmds = [line.strip() for line in Path(sys.argv[1]).read_text().splitlines()
            if line.strip() and not line.startswith("#")]
    logdir = Path(sys.argv[2])
    logdir.mkdir(parents=True, exist_ok=True)
    q: queue.Queue = queue.Queue()
    for i, c in enumerate(cmds):
        q.put((i, c))
    lock = threading.Lock()
    workers = n_gpus()
    print(f"[queue] {len(cmds)} commands on {workers} GPU worker(s), nproc={os.cpu_count()}", flush=True)

    def work(gpu: int) -> None:
        while True:
            try:
                i, c = q.get_nowait()
            except queue.Empty:
                return
            t0 = time.time()
            env = dict(os.environ, TTM_CUDA_DEVICE=str(gpu))
            with open(logdir / f"{i:03d}.log", "w") as log:
                log.write(f"$ {c}\n")
                log.flush()
                rc = subprocess.run(["bash", "-c", c], stdout=log, stderr=subprocess.STDOUT, env=env).returncode
            with lock:
                print(f"[queue] gpu{gpu} #{i:03d} rc={rc} {time.time() - t0:7.1f}s  {c}", flush=True)

    threads = [threading.Thread(target=work, args=(g,)) for g in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == "__main__":
    main()
