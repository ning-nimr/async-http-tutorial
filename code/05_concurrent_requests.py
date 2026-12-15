"""
示例 5: 并发请求
使用 asyncio.gather 并发发送多个 HTTP 请求，大幅提升效率。
"""
import asyncio
import aiohttp
from aiohttp import ClientTimeout


async def fetch_user(session: aiohttp.ClientSession, user_id: int) -> dict:
    """获取单个用户信息"""
    url = f"https://jsonplaceholder.typicode.com/users/{user_id}"
    async with session.get(url, timeout=ClientTimeout(total=10)) as response:
        response.raise_for_status()
        return await response.json()


async def fetch_all_users_sequential(session: aiohttp.ClientSession, user_ids: list[int]) -> list[dict]:
    """顺序获取所有用户（慢）"""
    users = []
    for user_id in user_ids:
        user = await fetch_user(session, user_id)
        users.append(user)
    return users


async def fetch_all_users_concurrent(session: aiohttp.ClientSession, user_ids: list[int]) -> list[dict]:
    """并发获取所有用户（快）"""
    tasks = [fetch_user(session, uid) for uid in user_ids]
    return await asyncio.gather(*tasks, return_exceptions=True)


async def fetch_with_semaphore(session: aiohttp.ClientSession, user_id: int, semaphore: asyncio.Semaphore) -> dict:
    """使用信号量限制并发数"""
    async with semaphore:
        url = f"https://jsonplaceholder.typicode.com/users/{user_id}"
        async with session.get(url, timeout=ClientTimeout(total=10)) as response:
            response.raise_for_status()
            return await response.json()


async def fetch_limited_concurrency(user_ids: list[int], max_concurrent: int = 5) -> list[dict]:
    """限制并发数的请求"""
    semaphore = asyncio.Semaphore(max_concurrent)
    async with aiohttp.ClientSession() as session:
        tasks = [
            fetch_with_semaphore(session, uid, semaphore)
            for uid in user_ids
        ]
        return await asyncio.gather(*tasks, return_exceptions=True)


async def main() -> None:
    user_ids = list(range(1, 11))  # 获取 1-10 号用户

    # 顺序请求（慢）
    start = asyncio.get_event_loop().time()
    async with aiohttp.ClientSession() as session:
        sequential_results = await fetch_all_users_sequential(session, user_ids)
    sequential_time = asyncio.get_event_loop().time() - start
    print(f"顺序请求耗时: {sequential_time:.2f} 秒")

    # 并发请求（快）
    start = asyncio.get_event_loop().time()
    async with aiohttp.ClientSession() as session:
        concurrent_results = await fetch_all_users_concurrent(session, user_ids)
    concurrent_time = asyncio.get_event_loop().time() - start
    print(f"并发请求耗时: {concurrent_time:.2f} 秒")
    print(f"加速比: {sequential_time / concurrent_time:.1f}x")

    # 限制并发数
    limited_results = await fetch_limited_concurrency(user_ids, max_concurrent=3)
    print(f"限制并发数请求完成，成功获取 {len([r for r in limited_results if isinstance(r, dict)])} 个用户")

    # 输出结果
    print("\n获取到的用户:")
    for user in concurrent_results:
        if isinstance(user, dict):
            print(f"  - {user['name']} ({user['email']})")


if __name__ == "__main__":
    asyncio.run(main())
