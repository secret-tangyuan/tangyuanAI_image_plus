# -*- coding: utf-8 -*-
"""tangyuanai_image_plus —— 图片生成子系统插件包。

tangyuanAI 核心把图片生成实现拆出来作为可独立 pip 安装的插件。
安装后通过 ``tangyuanAI.imaging`` 命名空间访问：
    from tangyuanAI.imaging import ImageGenerator, ImageProvider

详见：https://github.com/secret-tangyuan/tangyuanAI
"""
from __future__ import annotations

import argparse
import importlib
from types import ModuleType
from typing import Any

# ----------------------------------------------------------------------------
# 插件契约（tangyuanAI.plugin_api.PluginModule）
# ----------------------------------------------------------------------------

PLUGIN_NAME = "image"
PLUGIN_TYPE = "image_generation"
PLUGIN_TITLE = "Image Generation"
PLUGIN_DESCRIPTION = (
    "图片生成子系统：config-driven provider 路由（OpenAI 兼容 + 厂商方言），"
    "内置 SiliconFlow / DashScope / MiniMax / 火山引擎豆包模板，本地下载。"
)

# 内置 feature config 列表（与 tangyuanai.config.json schema 一致）。
# 这些 JSON 也放在本仓库根目录，作为 `tangyuanai plugin install <name>` 的中央模板下载源；
# 这里是 pip 安装场景的"内置"版本，避免重复下载。
PLUGIN_CONFIGS: list[dict[str, Any]] = [
    {
        "name": "image_generation",
        "type": "image_generation",
        "enabled": True,
        "config": {
            "provider": "siliconflow",
            "api_base": "https://api.siliconflow.cn/v1/images/generations",
            "api_key_env": "TANGYUAN_IMAGE_API_KEY",
            "default_model": "Qwen/Qwen-Image-Edit-2509",
            "default_image_size": "1024x1024",
            "request_template": {
                "model": "${model}",
                "prompt": "${prompt}",
                "image_size": "${image_size}",
                "negative_prompt": "${negative_prompt}",
                "num_inference_steps": "${num_inference_steps}",
                "guidance_scale": "${guidance_scale}",
                "cfg": "${cfg}",
                "seed": "${seed}",
                "image": "${image}",
                "batch_size": "${batch_size}",
            },
            "request_static": {"stream": False},
            "response_image_url_path": "data.0.url",
        },
    },
    {
        "name": "image_generation_dashscope",
        "type": "image_generation",
        "enabled": False,
        "config": {
            "provider": "dashscope",
            "api_base": "https://${env:DASHSCOPE_WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
            "api_key_env": "DASHSCOPE_API_KEY",
            "default_model": "qwen-image-3.0-pro",
            "request_template": {
                "model": "${model}",
                "input": {
                    "messages": [
                        {
                            "role": "user",
                            "content": [{"text": "${prompt}"}],
                        }
                    ]
                },
                "parameters": {
                    "prompt_extend": True,
                    "negative_prompt": "${negative_prompt}",
                    "size": "${image_size}",
                },
            },
            "response_image_url_path": "output.choices.0.message.content.0.image",
        },
    },
    {
        "name": "image_generation_minimax",
        "type": "image_generation",
        "enabled": False,
        "config": {
            "provider": "minimax",
            "api_base": "https://api.minimaxi.com/v1/image_generation",
            "api_key_env": "MINIMAX_API_KEY",
            "default_model": "image-01",
            "request_template": {
                "model": "${model}",
                "prompt": "${prompt}",
                "aspect_ratio": "${aspect_ratio}",
                "width": "${width}",
                "height": "${height}",
                "response_format": "url",
                "seed": "${seed}",
                "n": "${n}",
                "prompt_optimizer": "${prompt_optimizer}",
                "aigc_watermark": "${aigc_watermark}",
            },
            "request_static": {"response_format": "url"},
            "response_image_url_path": "data.image_urls",
        },
    },
    {
        "name": "image_generation_doubao",
        "type": "image_generation",
        "enabled": False,
        "config": {
            "provider": "doubao",
            "api_base": "https://ark.cn-beijing.volces.com/api/v3/images/generations",
            "api_key_env": "ARK_API_KEY",
            "default_model": "doubao-seedream-4-0-250828",
            "request_template": {
                "model": "${model}",
                "prompt": "${prompt}",
                "image": "${image}",
                "size": "${image_size}",
                "seed": "${seed}",
                "sequential_image_generation": "${sequential_image_generation}",
                "guidance_scale": "${guidance_scale}",
                "output_format": "${output_format}",
                "response_format": "${response_format}",
                "watermark": "${watermark}",
            },
            "response_image_url_path": "data.0.url",
        },
    },
]


# ----------------------------------------------------------------------------
# 公开 API（聚合层）
# ----------------------------------------------------------------------------

from .generator import ImageGenerator  # noqa: E402
from .provider import (  # noqa: E402
    HttpJsonImageProvider,
    ImageError,
    ImageProvider,
    download_urls,
    render_template,
    resolve_json_path,
    resolve_url_template,
)


__all__ = [
    "ImageProvider",
    "ImageError",
    "ImageGenerator",
    "HttpJsonImageProvider",
    "download_urls",
    "render_template",
    "resolve_json_path",
    "resolve_url_template",
    # 插件契约字段
    "PLUGIN_NAME", "PLUGIN_TYPE", "PLUGIN_TITLE", "PLUGIN_DESCRIPTION",
    "PLUGIN_CONFIGS",
]


# ----------------------------------------------------------------------------
# 插件契约方法
# ----------------------------------------------------------------------------


def get_api() -> ModuleType:
    """返回本模块自身（已聚合全部公开 API）。"""
    return importlib.import_module(__name__)


def add_cli_subparsers(subparsers: argparse._SubParsersAction) -> None:
    """挂载 ``tangyuanai image-gen ...`` 子命令（核心 cli 已默认挂载，无需插件主动注册）。"""
    # 核心 cli.py 默认 ``try: from .imaging import ... add_subparser`` 已经覆盖；
    # 留空让插件只声明 PLUGIN_TYPE，路由由核心处理。
    pass


def check() -> tuple[bool, str]:
    """环境自检：核心依赖（httpx / pydantic / loguru / pyyaml）是否可用。"""
    missing = []
    for mod_name in ("httpx", "pydantic", "loguru", "yaml"):
        try:
            importlib.import_module(mod_name)
        except ImportError:
            missing.append(mod_name)
    if missing:
        return False, f"缺失依赖: {', '.join(missing)}。请升级 tangyuanAI: pip install -U tangyuanAI"
    return True, "OK"