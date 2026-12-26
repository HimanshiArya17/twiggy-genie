
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            result = await session.call_tool(
                "cancel_order",
                {
                    "order_id": "55eb9890-8810-4754-8113-ab81a886dda2"
                }
            )

            print("\nCANCEL ORDER")
            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())
