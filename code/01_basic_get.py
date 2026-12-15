"""
示例 1: 基础 GET 请求
使用 aiohttp 发送异步 GET 请求获取 JSON 数据。
"""
import asyncio
import aiohttp


async def fetch_user(session: aiohttp.ClientSession, user_id: int) -> dict:
    """异步获取单个用户信息"""
    url = f"https://jsonplaceholder.typicode.com/users/{user_id}"
    async with session.get(url) as response:
        response.raise_for_status()  # 检查 HTTP 状态码
        return await response.json()


async def main() -> None:
    async with aiohttp.ClientSession() as session:
        user = await fetch_user(session, user_id=1)
        print(f"用户名: {user['name']}")
        print(f"邮箱: {user['email']}")
        print(f"城市: {user['address']['city']}")


if __name__ == "__main__":
    asyncio.run(main())
