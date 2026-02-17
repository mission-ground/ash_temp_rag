import logging
import time
from contextlib import contextmanager

import psutil

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

logger = logging.getLogger("perf")

def _get_gpu_util_nvidia(index: int = 0):
    # nvidia-ml-py가 제공하는 pynvml 모듈을 이용(설치되어 있지 않으면 None)
    try:
        from pynvml import (
            nvmlInit, nvmlShutdown,
            nvmlDeviceGetHandleByIndex,
            nvmlDeviceGetUtilizationRates,
            nvmlDeviceGetMemoryInfo,
        )
        nvmlInit()
        h = nvmlDeviceGetHandleByIndex(index)
        util = nvmlDeviceGetUtilizationRates(h)     # util.gpu / util.memory (0~100) 형태로 제공되는 예가 흔함
        mem = nvmlDeviceGetMemoryInfo(h)
        nvmlShutdown()
        return {
            "gpu_util_pct": int(util.gpu),
            "gpu_mem_util_pct": int(util.memory),
            "gpu_mem_used_mb": int(mem.used / (1024 * 1024)),
            "gpu_mem_total_mb": int(mem.total / (1024 * 1024)),
        }
    except Exception:
        return None

@contextmanager
def log_section(name: str, *, include_gpu: bool = False):
    proc = psutil.Process()

    t0 = time.perf_counter()
    cpu0 = psutil.cpu_percent(interval=None)  # 첫 호출은 0.0일 수 있어 “워밍업”이 필요할 수 있음
    vm0 = psutil.virtual_memory()
    net0 = psutil.net_io_counters()

    try:
        yield
    finally:
        dt = time.perf_counter() - t0
        cpu1 = psutil.cpu_percent(interval=None)
        vm1 = psutil.virtual_memory()
        net1 = psutil.net_io_counters()

        # system-wide 델타(이 프로세스만의 네트워크 사용량은 OS/플랫폼별로 별도 계측이 필요)
        sent_mb = (net1.bytes_sent - net0.bytes_sent) / (1024 * 1024)
        recv_mb = (net1.bytes_recv - net0.bytes_recv) / (1024 * 1024)

        msg = (
            f"{name} elapsed_sec={dt:.3f} "
            f"cpu_pct~={cpu1:.1f} "  # “직전 호출 이후” 비율
            f"mem_used_pct={vm1.percent:.1f} "
            f"net_sent_mb={sent_mb:.2f} net_recv_mb={recv_mb:.2f}"
        )

        if include_gpu:
            gpu = _get_gpu_util_nvidia(0)
            if gpu:
                msg += (
                    f" gpu_util_pct={gpu['gpu_util_pct']} "
                    f"gpu_mem_util_pct={gpu['gpu_mem_util_pct']} "
                    f"gpu_mem_used_mb={gpu['gpu_mem_used_mb']}/{gpu['gpu_mem_total_mb']}"
                )

        logger.info(msg)
