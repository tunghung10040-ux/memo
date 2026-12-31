import time
from pathlib import Path
FLAG = Path(__file__).parent / "pause.flag"

def wait():
    """Đứng chờ khi người dùng tạm dừng. Trả về số giây đã chờ."""
    start = time.time()
    while FLAG.exists(): time.sleep(0.3)
    return time.time() - start
