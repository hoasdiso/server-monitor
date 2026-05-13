import psutil
import time

_last_net = None
_last_time = None


def collect_metrics() -> dict:
    global _last_net, _last_time

    cpu = psutil.cpu_percent(interval=1)

    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    net = psutil.net_io_counters()

    now = time.monotonic()
    if _last_net is not None and _last_time is not None:
        elapsed = now - _last_time
        sent_speed = (net.bytes_sent - _last_net.bytes_sent) / elapsed
        recv_speed = (net.bytes_recv - _last_net.bytes_recv) / elapsed
    else:
        sent_speed = 0.0
        recv_speed = 0.0

    _last_net = net
    _last_time = now

    return {
        "cpu_percent": cpu,
        "mem_total": mem.total,
        "mem_used": mem.used,
        "mem_percent": mem.percent,
        "disk_total": disk.total,
        "disk_used": disk.used,
        "disk_percent": disk.percent,
        "net_bytes_sent": net.bytes_sent,
        "net_bytes_recv": net.bytes_recv,
        "net_sent_speed": max(0.0, sent_speed),
        "net_recv_speed": max(0.0, recv_speed),
    }
