
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("\n1. SEARCH RESTAURANTS")
            result = await session.call_tool(
                "search_restaurants",
                {"city": "Delhi"}
            )
            print(result.content)

            print("\n2. GET MENU")
            result = await session.call_tool(
                "get_menu",
                {"restaurant_id": "R009"}
            )
            print(result.content)

            print("\n3. VIEW CART")
            result = await session.call_tool(
                "view_cart",
                {}
            )
            print(result.content)
            print("\n4. ADD TO CART")

            result = await session.call_tool(
                "add_to_cart",
                {
                    "dish_id": "D0201",
                    "quantity": 1
                }
            )

            print(result.content)
            print("\n5. VERIFY CART")

            result = await session.call_tool(
                "view_cart",
                {}
            )
            print(result.content)

            print("\n6. PREVIEW ORDER")
            result = await session.call_tool(
                "preview_order",
                {}
            )
            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())
