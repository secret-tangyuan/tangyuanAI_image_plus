# tangyuanAI Image Generation Plugin

[tangyuanAI](https://github.com/secret-tangyuan/tangyuanAI) 的图片生成插件包。

提供：
- **config-driven provider 路由**：用 `tangyuanai.config.json` 描述厂商方言（`request_template` + `response_image_url_path`）
- **内置模板**：SiliconFlow / DashScope / MiniMax / 火山引擎豆包
- **本地下载**：URL → 本地路径
- **OpenAI 兼容**：所有 provider 走同一个 `HttpJsonImageProvider`，只是模板不同

## 安装

```bash
pip install tangyuanAI
pip install tangyuanai-image-plus
```

或一次性：

```bash
pip install "tangyuanAI[all]"
```

## 使用

### 1. 准备 API Key

```bash
# SiliconFlow（默认模板 image_generation 用这个）
export TANGYUAN_IMAGE_API_KEY=sk-xxx

# 阿里百炼 DashScope
export DASHSCOPE_WORKSPACE_ID=ws-12345
export DASHSCOPE_API_KEY=sk-xxx

# MiniMax
export MINIMAX_API_KEY=eyJhbGciOiJIUzI1NiJ9.xxx

# 火山引擎方舟（豆包）
export ARK_API_KEY=xxx
```

### 2. 写 `tangyuanai.config.json`

复制任一内置模板：

```bash
tangyuanai plugin install image_generation
# 自动把 image_generation.json 合并到 tangyuanai.config.json
```

或自己写：

```json
{
  "features": [
    {
      "name": "image_generation",
      "type": "image_generation",
      "enabled": true,
      "config": {
        "provider": "siliconflow",
        "api_base": "https://api.siliconflow.cn/v1/images/generations",
        "api_key_env": "TANGYUAN_IMAGE_API_KEY",
        "default_model": "Qwen/Qwen-Image-Edit-2509",
        "request_template": {
          "model": "${model}",
          "prompt": "${prompt}",
          "image_size": "${image_size}"
        },
        "response_image_url_path": "data.0.url"
      }
    }
  ]
}
```

### 3. 生成图片

```python
from tangyuanAI.imaging import ImageGenerator

gen = ImageGenerator()  # 默认读 ./tangyuanai.config.json
urls = gen.generate(prompt="a man at venice beach", model="Qwen/Qwen-Image-Edit-2509")
for u in urls:
    print(u)
```

或 CLI：

```bash
tangyuanai image-gen "a man at venice beach" --download
```

## 内置模板

| 模板 | 厂商 | api_base | 默认模型 |
|---|---|---|---|
| `image_generation` | SiliconFlow | `https://api.siliconflow.cn/v1/images/generations` | `Qwen/Qwen-Image-Edit-2509` |
| `image_generation_dashscope` | 阿里百炼 | `https://<workspace>.cn-beijing.maas.aliyuncs.com/.../generation` | `qwen-image-3.0-pro` |
| `image_generation_minimax` | MiniMax | `https://api.minimaxi.com/v1/image_generation` | `image-01` |
| `image_generation_doubao` | 火山引擎豆包 | `https://ark.cn-beijing.volces.com/api/v3/images/generations` | `doubao-seedream-4-0-250828` |

## 协议

Apache License 2.0