# Python 异步 HTTP 请求教程

本教程涵盖 Python 异步 HTTP 请求的核心概念，包含 6 个实战代码示例。

## 前置要求

- Python 3.10+
- aiohttp 库

安装依赖：

```bash
pip install -r requirements.txt
```

## 示例列表

| 示例 | 文件名 | 说明 |
|------|--------|------|
| 1 | `01_basic_get.py` | 基础 GET 请求 |
| 2 | `02_post_request.py` | POST 请求（JSON + 表单） |
| 3 | `03_timeout_settings.py` | 超时设置 |
| 4 | `04_exception_handling.py` | 异常处理 |
| 5 | `05_concurrent_requests.py` | 并发请求 |
| 6 | `06_retry_mechanism.py` | 重试机制 |

## 快速开始

```bash
# 运行任意示例
python code/01_basic_get.py
```

## 核心概念

### asyncio

Python 内置的异步编程框架，使用 `async`/`await` 语法。

### aiohttp

异步 HTTP 客户端/服务端库，基于 asyncio 构建。

### ClientSession

aiohttp 的核心对象，管理连接池和生命周期。

## 运行全部示例

```bash
for f in code/0*.py; do
  echo "=== $f ==="
  python "$f"
done
```

## 许可证

MIT License
