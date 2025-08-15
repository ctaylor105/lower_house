import gc
import os
import logging

from collections import Counter
import psutil
from psutil._common import bytes2human


class MemoryMonitor:

    def __init__(self, debug=False) -> None:
        self.last_mem: int = 0
        self.last_count: int = 0
        self.obj_count: dict[str, int] = {}
        self.debug = debug
        self.logger = None

    def print_stats(self) -> None:
        if self.logger is None:
            self.logger = logging.getLogger(__name__)
        gc.collect()
        counter: Counter = Counter()
        for obj in gc.get_objects():
            counter[type(obj).__name__] += 1
        for cls, count in counter.items():
            prev_count = self.obj_count.get(cls, 0)
            if count != prev_count:
                if self.debug:
                    self.logger.log(logging.DEBUG, f'{cls}={count} ({count - prev_count:+})')
                self.obj_count[cls] = count
        self.obj_count = {cls: count for cls, count in self.obj_count.items() if count > 0}
        obj_delta = len(self.obj_count) - self.last_count
        memory = psutil.Process(os.getpid()).memory_info().rss
        mem_delta = memory - self.last_mem

        self.logger.log(logging.INFO, 'Object count: ' + str(len(self.obj_count)))
        self.logger.log(logging.INFO, 'Object delta: ' + f'{obj_delta:+1g}')
        self.logger.log(logging.INFO, 'Current memory size: ' + bytes2human(memory) + ' ')
        self.logger.log(logging.INFO, ('Memory delta: ' + bytes2human(mem_delta, r"%(value)+.1f%(symbol)s") + '\n'))
        self.last_count = len(self.obj_count)
        self.last_mem = memory
