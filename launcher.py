from __future__ import annotations

import os
import platform
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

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


def start_server(py: Path) -> None:
    print("[3/3] 正在启动服务...")
    cmd = [str(py), "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", str(PORT)]

    if os.environ.get("NO_BROWSER") != "1":
        time.sleep(1)
        webbrowser.open(f"http://127.0.0.1:{PORT}")

    print(f"\n工具已启动： http://127.0.0.1:{PORT}")
    print("关闭方式：按 Ctrl + C")
    subprocess.run(cmd, check=True, cwd=ROOT)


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
