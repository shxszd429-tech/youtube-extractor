# TikTok 口播文案提取工具（小白可用版）

这是一个“输入 TikTok 链接 → 自动提取口播文案”的本地工具。  
你不需要懂代码，只要按下面步骤操作即可。

## 你最关心：能不能不碰终端，直接点开就用？

可以。
- **Windows：可以完全不敲命令**，双击 `start.vbs`（无黑框）或 `start.bat`（有黑框但更方便看报错）即可。
- **Mac/Linux：基本需要第一次在终端运行 `./start.sh`**（系统权限机制决定），之后就很省事。

### Windows
1. 安装 Python（3.10+），安装时勾选 **Add Python to PATH**。
2. 下载并解压本项目。
3. 推荐双击 `start.vbs`（完全无终端窗口）。
4. 或双击 `start.bat`（会显示一个黑框窗口，便于排错）。
5. 第一次会自动安装依赖（可能几分钟），完成后会自动打开网页。


### Mac / Linux
1. 安装 Python 3.10+。
2. 打开终端进入项目目录。
3. 执行：
   ```bash
   ./start.sh
   ```
4. 第一次会自动安装依赖，完成后会自动打开网页。

> 如果脚本没有执行权限，先运行 `chmod +x start.sh`。

---

## 页面里怎么操作

1. 把 TikTok 视频链接粘贴到输入框。
2. 模型建议先选 `base`（速度和准确率均衡）。
3. 点击「开始提取口播」。
4. 等待完成后复制文本即可。

---

## 常见问题

### 1) 第一次很慢
正常，首次需要下载模型与依赖。

### 2) 不装 ffmpeg 可以吗？
可以，本项目已内置 `imageio-ffmpeg`，不需要你手动安装系统 ffmpeg。

### 3) 有些链接失败
可能是地区限制、私密视频、或者 TikTok 临时限制。

### 4) 双击 `start` 没反应、也没打开网页怎么办？
最常见是 Python 没装好或没加到 PATH。按下面排查：

1. 先双击 `start.bat`（不要先用 `start.vbs`），看是否出现报错提示。  
2. 如果提示找不到 Python：重装 Python 3.10+，并勾选 **Add Python to PATH**。  
3. 如果显示启动成功但没自动打开网页，手动访问：`http://127.0.0.1:8000`。  
4. 如果仍失败，把 `start.bat` 黑框里的报错截图发给我。

### 5) 双击后终端一闪而过（秒退）怎么办？
这是 Windows 常见问题，我已经加了防秒退和日志：

1. 双击 `start.bat`（现在会保留窗口，不会秒关）。  
2. 如果失败，查看同目录 `startup.log`。  
3. 也可以双击 `start_debug.bat`，它会一直保留终端输出。  
4. 把窗口内容或 `startup.log` 发给我，我可以继续定位。

---

## 手动启动（开发者可用）

```bash
python launcher.py
```

或：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

---

## API

### `POST /api/transcribe`

```json
{
  "url": "https://www.tiktok.com/@username/video/1234567890",
  "model_size": "base"
}
```

返回示例：

```json
{
  "text": "...",
  "language": "en",
  "model_size": "base",
  "segments": [
    { "start": 0.0, "end": 2.3, "text": "..." }
  ]
}
```

---

## 免责声明

请仅处理你有权限使用的内容，并遵守平台条款与版权法规。
