from __future__ import annotations

import os
import platform
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv"
PORT = 8000


def _venv_python() -> Path:
    if platform.system().lower().startswith("win"):
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, cwd=ROOT)


def ensure_venv() -> Path:
    py = _venv_python()
    if not py.exists():
        print("[1/3] 正在创建虚拟环境...")
        _run([sys.executable, "-m", "venv", str(VENV_DIR)])
    return py


def install_requirements(py: Path) -> None:
    print("[2/3] 正在安装/更新依赖（首次可能较慢）...")
    _run([str(py), "-m", "pip", "install", "--upgrade", "pip"])
    _run([str(py), "-m", "pip", "install", "-r", "requirements.txt"])


def wait_for_server_ready(timeout_seconds: int = 60) -> bool:
    url = f"http://127.0.0.1:{PORT}/health"
    start = time.time()
    while time.time() - start < timeout_seconds:
        try:
            with urlopen(url, timeout=2) as resp:  # noqa: S310
                if resp.status == 200:
                    return True
        except URLError:
            time.sleep(0.5)
        except Exception:
            time.sleep(0.5)
    return False


def start_server(py: Path) -> None:
    print("[3/3] 正在启动服务...")
    cmd = [str(py), "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", str(PORT)]

    server_proc = subprocess.Popen(cmd, cwd=ROOT)

    if wait_for_server_ready():
        print(f"\n工具已启动： http://127.0.0.1:{PORT}")
        print("关闭方式：按 Ctrl + C")
        if os.environ.get("NO_BROWSER") != "1":
            webbrowser.open(f"http://127.0.0.1:{PORT}")
    else:
        print("\n⚠️ 服务启动超时：没有检测到健康检查接口。")
        print("你可以手动打开：http://127.0.0.1:8000")

    return_code = server_proc.wait()
    if return_code != 0:
        raise subprocess.CalledProcessError(return_code, cmd)


def main() -> int:
    try:
        py = ensure_venv()
        install_requirements(py)
        start_server(py)
        return 0
    except subprocess.CalledProcessError as exc:
        print(f"\n启动失败：{exc}")
        return exc.returncode or 1
    except KeyboardInterrupt:
        print("\n已手动停止。")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
