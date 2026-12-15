"""
示例 6: 重试机制
实现指数退避重试策略，应对临时性网络故障和服务端错误。
"""
import asyncio
import aiohttp
from aiohttp import ClientResponseError, ClientTimeout
from dataclasses import dataclass
from typing import Callable, Any


@dataclass
class RetryConfig:
    """重试配置"""
    max_retries: int = 3              # 最大重试次数
    base_delay: float = 1.0           # 基础延迟（秒）
    max_delay: float = 30.0           # 最大延迟（秒）
    exponential_base: float = 2.0     # 指数退避基数
    retryable_status: tuple = (408, 429, 500, 502, 503, 504)  # 可重试的 HTTP 状态码


async def fetch_with_backoff(
    session: aiohttp.ClientSession,
    url: str,
    config: RetryConfig | None = None,
) -> dict | None:
    """带指数退避的重试请求"""
    config = config or RetryConfig()

    for attempt in range(config.max_retries + 1):
        try:
            async with session.get(url, timeout=ClientTimeout(total=10)) as response:
                # 检查是否需要重试
                if response.status in config.retryable_status:
                    if attempt < config.max_retries:
                        delay = min(
                            config.base_delay * (config.exponential_base ** attempt),
                            config.max_delay,
                        )
                        print(f"  状态码 {response.status}，{delay:.1f} 秒后重试...")
                        await asyncio.sleep(delay)
                        continue
                    else:
                        print(f"  达到最大重试次数，放弃请求")
                        return None

                response.raise_for_status()
                return await response.json()

        except asyncio.TimeoutError:
            if attempt < config.max_retries:
                delay = min(
                    config.base_delay * (config.exponential_base ** attempt),
                    config.max_delay,
                )
                print(f"  请求超时，{delay:.1f} 秒后重试...")
                await asyncio.sleep(delay)
                continue
            print("  达到最大重试次数，放弃请求")
            return None

        except ClientResponseError as e:
            if e.status in config.retryable_status and attempt < config.max_retries:
                delay = min(
                    config.base_delay * (config.exponential_base ** attempt),
                    config.max_delay,
                )
                print(f"  HTTP {e.status}，{delay:.1f} 秒后重试...")
                await asyncio.sleep(delay)
                continue
            print(f"  HTTP 错误 {e.status}，不可重试")
            return None

    return None


async def fetch_with_jitter(
    session: aiohttp.ClientSession,
    url: str,
    config: RetryConfig | None = None,
) -> dict | None:
    """带随机抖动的重试（避免惊群效应）"""
    import random
    config = config or RetryConfig()

    for attempt in range(config.max_retries + 1):
        try:
            async with session.get(url, timeout=ClientTimeout(total=10)) as response:
                response.raise_for_status()
                return await response.json()
        except (asyncio.TimeoutError, ClientResponseError) as e:
            if attempt == config.max_retries:
                print(f"  达到最大重试次数")
                return None

            # 指数退避 + 随机抖动
            delay = min(
                config.base_delay * (config.exponential_base ** attempt),
                config.max_delay,
            )
            jitter = random.uniform(0, delay * 0.3)  # 添加 30% 随机抖动
            total_delay = delay + jitter
            print(f"  失败 ({e})，{total_delay:.1f} 秒后重试...")
            await asyncio.sleep(total_delay)

    return None


async def batch_fetch_with_retry(urls: list[str], config: RetryConfig | None = None) -> list[dict | None]:
    """批量并发请求，每个请求独立重试"""
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_with_backoff(session, url, config) for url in urls]
        return await asyncio.gather(*tasks, return_exceptions=True)


async def main() -> None:
    config = RetryConfig(
        max_retries=3,
        base_delay=1.0,
        max_delay=10.0,
    )

    # 正常请求
    print("=== 正常请求 ===")
    result = await fetch_with_backoff(
        aiohttp.ClientSession(),
        "https://jsonplaceholder.typicode.com/users/1",
        config,
    )
    if result:
        print(f"成功: {result['name']}")

    # 404 请求（不可重试）
    print("\n=== 404 请求 ===")
    result = await fetch_with_backoff(
        aiohttp.ClientSession(),
        "https://jsonplaceholder.typicode.com/users/99999",
        config,
    )
    print(f"结果: {result}")

    # 带抖动重试
    print("\n=== 带抖动重试 ===")
    result = await fetch_with_jitter(
        aiohttp.ClientSession(),
        "https://jsonplaceholder.typicode.com/users/2",
        config,
    )
    if result:
        print(f"成功: {result['name']}")

    # 批量并发重试
    print("\n=== 批量并发请求 ===")
    urls = [
        f"https://jsonplaceholder.typicode.com/users/{i}"
        for i in range(1, 6)
    ]
    results = await batch_fetch_with_retry(urls, config)
    successful = [r for r in results if isinstance(r, dict)]
    print(f"批量请求完成: {len(successful)}/{len(urls)} 成功")


if __name__ == "__main__":
    asyncio.run(main())
