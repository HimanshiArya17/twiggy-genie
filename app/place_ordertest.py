
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("\nPLACING TEST ORDER")

            result = await session.call_tool(
                "place_order",
                {
                    "confirmation_id": "c95a736c-5719-45ab-9f98-65b06d32bf77"
                }
            )

            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())
