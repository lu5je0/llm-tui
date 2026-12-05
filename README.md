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
./llm-tui sync-pi
```

模型由 systemd 用户服务 `llm-tui-model.service` 运行。界面显示加载、就绪和失败状态。切换会先卸载此管理器启动的模型，再加载选中的模型。服务按需启动。

打开 `llm-tui` 或按 `r` 刷新时，会把本地文件齐全的模型同步到 Pi 的默认模型列表。模型就绪后，它会成为 Pi 新会话的默认模型。也可运行 `./llm-tui sync-pi` 手动同步。Pi CLI 的 `all` 视图可以查看其他提供商，模型范围为空时 Pi 会使用自己的默认列表。只想管理服务时，可在 `.env` 设置 `PI_SYNC_DEFAULT_MODEL=0`。

| 后端 | API | 模型 |
| --- | --- | --- |
| llama.cpp Vulkan | `http://127.0.0.1:8080/v1` | 自动扫描 `~/Models` 顶层的 GGUF，分片模型作为一项显示 |
| Strata HIP | `http://127.0.0.1:18782/v1` | Qwen4 35B A3B |
| Strata HIP 发布版 | `http://127.0.0.1:18781/v1` | Qwen3.8 Flash-Next IQ2_XS、IQ3_XXS |

## 启动配置

在 `profiles.json` 管理两个后端的启动参数。

- `llama.defaults` 设置自动发现的 GGUF 共用的监听地址、端口、上下文和启动参数。`llama.overrides` 按 `match` 匹配 GGUF 文件名，多个匹配项按顺序应用。`args` 替换继承的参数列表，`extra_args` 追加参数，`mmproj` 指定视觉投影文件。
- `strata.profiles` 为每个模型指定 `context`、监听地址、权重路径和 `engine`。`engine.args` 保存引擎参数，`engine.vision` 保存视觉配置。`strata.server_args` 保存共用的服务参数。
- `context` 的单位是 token。模型列表、实际启动参数和 Pi 的 `contextWindow` 都使用它。编辑后按 `r` 刷新列表，重启对应模型以应用后端参数。

`@models@` 指向 `.env` 里的 `MODELS_DIR`，默认是 `~/Models`。`@runtime@` 指向项目的 `runtime/`。复制 `.env.example` 为 `.env` 后可填写本机路径，路径包含空格时用引号包起来。设置 `STRATA_HOST` 时会覆盖 Qwen4 Strata 预设的 `host`。

## 运行时目录

- `runtime/llama/` 放 llama.cpp Vulkan 发行包，`llama-server` 和同包动态库应在同一目录。配置使用 b12973 的参数。
- `runtime/strata-rx7900/` 和 `runtime/strata-release/` 分别放 Strata HIP 引擎包与 Control/Terminal 包。两个 Flash-Next 预设使用 Strata 0.1.56。
- `runtime/strata-qwen4/` 放 Qwen4 HIP 引擎、`strata-vision` 和与引擎匹配的 `terminal/`，并复用 `runtime/strata-release/python/` 的 Python 运行时。可按显卡和 Strata 版本修改 `profiles.json`。
- 在 `state/` 下准备 `llama.key` 和 `strata.key`，每个文件一行 API key。`strata.key` 用于 Qwen4 预设。

Strata 的模型包、模型权重和草稿权重放在 `$MODELS_DIR/strata`。模型权重、发行包和 API 凭据需自行准备。使用 Pi 时可以把 `~/.pi/agent/models.json` 软链接到本项目的 `models.json`，由 `llm-tui` 同步模型条目、地址和 key。
