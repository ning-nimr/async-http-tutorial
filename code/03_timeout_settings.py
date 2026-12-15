"""
示例 3: 超时设置
配置连接超时和读取超时，防止请求无限期挂起。
"""
import asyncio
import aiohttp
from aiohttp import ClientTimeout


async def fetch_with_timeout(session: aiohttp.ClientSession, url: str, timeout: float = 5.0) -> dict:
    """带超时的 GET 请求"""
    async with session.get(url, timeout=ClientTimeout(total=timeout)) as response:
        response.raise_for_status()
        return await response.json()


async def fetch_with_per_request_timeout(session: aiohttp.ClientSession, url: str) -> dict:
    """使用 ClientSession 级别的超时配置"""
    timeout = ClientTimeout(
        total=10,           # 整个请求的总超时时间（秒）
        connect=3,          # 建立连接的超时时间（秒）
        sock_read=5,        # 读取响应的超时时间（秒）
        sock_connect=3,     # socket 连接的超时时间（秒）
    )
    async with session.get(url, timeout=timeout) as response:
        response.raise_for_status()
        return await response.json()


async def main() -> None:
    # 方法 1: 单次请求超时
    async with aiohttp.ClientSession() as session:
        try:
            data = await fetch_with_timeout(
                session,
                "https://jsonplaceholder.typicode.com/users/1",
                timeout=5.0,
            )
            print(f"请求成功: {data['name']}")
        except asyncio.TimeoutError:
            print("请求超时!")

    # 方法 2: Session 级超时配置
    timeout = ClientTimeout(total=10, connect=3, sock_read=5)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            data = await fetch_with_per_request_timeout(
                session,
                "https://jsonplaceholder.typicode.com/users/2",
            )
            print(f"请求成功: {data['name']}")
        except asyncio.TimeoutError:
            print("请求超时!")


if __name__ == "__main__":
    asyncio.run(main())
