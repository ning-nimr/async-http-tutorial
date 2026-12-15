"""
示例 2: POST 请求
发送 JSON 数据到 API 并处理响应。
"""
import asyncio
import aiohttp


async def create_post(session: aiohttp.ClientSession, title: str, body: str, user_id: int) -> dict:
    """异步创建一篇帖子"""
    url = "https://jsonplaceholder.typicode.com/posts"
    payload = {
        "title": title,
        "body": body,
        "userId": user_id,
    }
    headers = {"Content-Type": "application/json"}

    async with session.post(url, json=payload, headers=headers) as response:
        response.raise_for_status()
        result = await response.json()
        print(f"创建成功! ID: {result['id']}")
        return result


async def send_form_data(session: aiohttp.ClientSession) -> dict:
    """使用表单数据 POST"""
    url = "https://httpbin.org/post"
    data = aiohttp.FormData()
    data.add_field("name", "Async Tutorial")
    data.add_field("description", "Python aiohttp POST example")

    async with session.post(url, data=data) as response:
        response.raise_for_status()
        return await response.json()


async def main() -> None:
    async with aiohttp.ClientSession() as session:
        # JSON POST
        post = await create_post(
            session,
            title="Async HTTP",
            body="这是使用 aiohttp 创建的第一篇异步帖子",
            user_id=1,
        )

        # Form POST
        form_result = await send_form_data(session)
        print(f"表单提交成功: {form_result['form']}")


if __name__ == "__main__":
    asyncio.run(main())
