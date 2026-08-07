# tangyuanAI Image Generation Plugins

中央 plugin config 仓库 — `tangyuanai plugin install <name>` 从这里下载 config 到本地 `tangyuanai.config.json`。

## 文件命名 = plugin name

每个 `.json` 文件 = 一个 plugin：

| 文件 | 说明 | 状态 |
|---|---|---|
| `image_generation.json` | SiliconFlow 图片生成（flat body） | ✅ 默认 |
| `image_generation_dashscope.json` | 阿里百炼 / DashScope（nested OpenAI chat body） | 默认禁用，需 `enabled: true` 才用 |
| `image_generation_minimax.json` | MiniMax（`/v1/image_generation`，`aspect_ratio` / `n` / `data.image_urls` 数组响应） | 默认禁用，需 `enabled: true` 才用 |
| `image_generation_doubao.json` | 火山引擎豆包 Seedream（OpenAI images 兼容，`data[].url`） | 默认禁用，需 `enabled: true` 才用 |

## 安装示例

```bash
# 安装 SiliconFlow 版（默认启用）
tangyuanai plugin install image_generation

# 启用 DashScope 版（需先设 DASHSCOPE_WORKSPACE_ID + DASHSCOPE_API_KEY）
export DASHSCOPE_WORKSPACE_ID=ws-12345
export DASHSCOPE_API_KEY=sk-xxx
tangyuanai plugin install image_generation_dashscope

# MiniMax 版（需 MINIMAX_API_KEY）
export MINIMAX_API_KEY=eyJhbGciOiJIUzI1NiJ9.xxx
tangyuanai plugin install image_generation_minimax
tangyuanai image-gen "a man at venice beach" --feature image_generation_minimax --download

# 豆包版（需 ARK_API_KEY，火山引擎方舟）
export ARK_API_KEY=xxx
tangyuanai plugin install image_generation_doubao
tangyuanai image-gen "夕阳下的雪山" --feature image_generation_doubao --download

# 列出已装
tangyuanai plugin list
```

## 添加新 plugin

1. 复制任一现有 `.json` 改 `name` / `provider` / `request_template` / `response_image_url_path` / `api_key_env`
2. 提交 PR
3. 合并后用户 `tangyuanai plugin install <your_plugin_name>` 即可用

## Schema 关键字段

- `config.request_template`：JSON 模板，`${var}` 占位符会从 `tangyuanai.image_generate(prompt=..., ...)` 替换；值为 null 的字段会被剔除
- `config.response_image_url_path`：JSON path 表达式，从响应里抽图片 URL（`data.0.url` / `output.choices.0.message.content.0.image` 等）
- `config.request_static`：每次请求都带的静态字段（不被模板覆盖）
- `config.api_key_env`：env 变量名（key 从 env 读，不写明文）
- `config.api_base`：**完整端点 URL（含路径）**，如 `https://api.siliconflow.cn/v1/images/generations`（不是只到 `/v1`）；支持 `${env:VAR}` 占位符（动态子域）
