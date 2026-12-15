"""
示例 4: 异常处理
捕获和处理各种异步 HTTP 请求中可能出现的异常。
"""
import asyncio
import aiohttp
from aiohttp import ClientError, ClientTimeout, ClientResponseError


async def safe_fetch(session: aiohttp.ClientSession, url: str) -> dict | None:
    """安全地获取数据，捕获所有可能的异常"""
    try:
        async with session.get(url, timeout=ClientTimeout(total=10)) as response:
            # HTTP 状态码异常（4xx, 5xx）
            response.raise_for_status()
            return await response.json()

    except aiohttp.ClientResponseError as e:
        # HTTP 错误状态码（404, 500 等）
        print(f"HTTP 错误 [{e.status}]: {e.message}")
        return None

    except aiohttp.ClientConnectorError as e:
        # 连接错误（DNS 解析失败、连接被拒绝等）
        print(f"连接错误: {e}")
        return None

    except asyncio.TimeoutError:
        # 超时错误
        print("请求超时!")
        return None

    except ClientError as e:
        # aiohttp 其他客户端错误
        print(f"客户端错误: {e}")
        return None

    except Exception as e:
        # 其他未预期错误
        print(f"未知错误: {e}")
        return None


async def fetch_with_retry(session: aiohttp.ClientSession, url: str, max_retries: int = 3) -> dict | None:
    """带重试的异常处理"""
    for attempt in range(1, max_retries + 1):
        try:
            async with session.get(url, timeout=ClientTimeout(total=10)) as response:
                response.raise_for_status()
                return await response.json()
        except (ClientResponseError, asyncio.TimeoutError) as e:
            print(f"第 {attempt} 次尝试失败: {e}")
            if attempt == max_retries:
                print("已达到最大重试次数")
                return None
            await asyncio.sleep(2 ** attempt)  # 指数退避


async def main() -> None:
    async with aiohttp.ClientSession() as session:
        # 正常请求
        result = await safe_fetch(session, "https://jsonplaceholder.typicode.com/users/1")
        if result:
            print(f"成功获取用户: {result['name']}")

        # 404 请求
        result = await safe_fetch(session, "https://jsonplaceholder.typicode.com/users/999999")
        if result is None:
            print("请求返回 None（可能为 404）")

        # 无效域名
        result = await safe_fetch(session, "https://this-domain-does-not-exist-12345.com")
        if result is None:
            print("无效域名请求返回 None")

        # 带重试的请求
        result = await fetch_with_retry(session, "https://jsonplaceholder.typicode.com/users/2")
        if result:
            print(f"重试成功: {result['name']}")


if __name__ == "__main__":
    asyncio.run(main())
