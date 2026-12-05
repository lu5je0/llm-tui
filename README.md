# LLM TUI

在 Linux 终端里统一管理 llama.cpp 和 Strata。需要 Python 3、带 curses 的终端和正在运行的 systemd 用户管理器。

## 使用

运行 `./llm-tui` 打开模型列表。方向键或 `j` / `k` 选择，回车启动或切换模型，`s` 停止，`l` 看日志，`r` 刷新，`q` 退出界面。退出界面后，已启动的模型继续运行。

```sh
./llm-tui list
./llm-tui start strata:qwen4
./llm-tui status
./llm-tui logs -f
./llm-tui stop
```

模型由 systemd 用户服务 `llm-tui-model.service` 运行。界面显示加载、就绪和失败状态。切换会先卸载此管理器启动的模型，再加载选中的模型。服务按需启动。

| 后端 | API | 模型 |
| --- | --- | --- |
| llama.cpp Vulkan | `http://127.0.0.1:8080/v1` | 自动扫描 `~/Models` 顶层的 GGUF，分片模型作为一项显示 |
| Strata HIP | `http://127.0.0.1:18782/v1` | Qwen4 35B A3B，256K、CPU 视觉、MTP |
| Strata HIP 发布版 | `http://127.0.0.1:18781/v1` | Qwen3.8 Flash-Next IQ2_XS、IQ3_XXS |

复制 `.env.example` 为 `.env`。`MODELS_DIR` 默认是 `~/Models`，`STRATA_HOST` 用于设置 Qwen4 Strata 的监听地址。修改后按 `r` 刷新列表，地址在下次启动模型时生效。目录名包含空格时用引号包起来。

## 运行时目录

- `runtime/llama/` 放 llama.cpp Vulkan 发行包，`llama-server` 和同包动态库应在同一目录。配置使用 b12973 的参数。
- `runtime/strata-rx7900/` 和 `runtime/strata-release/` 分别放 Strata HIP 引擎包与 Control/Terminal 包。两个 Flash-Next 预设使用 Strata 0.1.56。
- `runtime/strata-qwen4/` 放 Qwen4 HIP 引擎、`strata-vision` 和与引擎匹配的 `terminal/`，并复用 `runtime/strata-release/python/` 的 Python 运行时。可按显卡和 Strata 版本修改 `profiles.json`。
- 在 `state/` 下准备 `llama.key` 和 `strata.key`，每个文件一行 API key。`strata.key` 用于 Qwen4 预设。

Strata 的模型包、模型权重和草稿权重放在 `$MODELS_DIR/strata`，具体文件路径和启动参数见 `profiles.json`。模型权重、发行包和 API 凭据需自行准备。使用 Pi 时可以把 `~/.pi/agent/models.json` 软链接到本项目的 `models.json`，对应填入 API 地址和 key。
