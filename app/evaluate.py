import traceback
import json
import getpass
from pathlib import Path

import httpx
from dotenv import load_dotenv

from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from app.agent import llm, tools, SYSTEM_PROMPT


BASE_URL = "http://127.0.0.1:8000"
PROJECT_DIR = Path(__file__).resolve().parent.parent
INTENTS_FILE = PROJECT_DIR / "twiggy_dataset"/"twiggy_genie_v1"/"intents.json"
REPORT_FILE = PROJECT_DIR / "evaluation_report.json"

load_dotenv(PROJECT_DIR / ".env")

# Block real order placement and cancellation during evaluation.
SAFE_TOOLS = [
    tool
    for tool in tools
    if tool.name not in {"place_order", "cancel_order"}
]

eval_agent = create_react_agent(
    model=llm,
    tools=SAFE_TOOLS,
    prompt=SYSTEM_PROMPT,
    checkpointer=MemorySaver()
)


def login(email, password):
    response = httpx.post(
        f"{BASE_URL}/auth/login",
        data={
            "username": email,
            "password": password
        },
        timeout=20
    )
    response.raise_for_status()
    return response.json()["access_token"]


def update_test_profile(token, profile):
    payload = {
        "city": profile.get("city", "Delhi"),
        "diet_preference": profile.get("diet", "any"),
        "allergens": profile.get("allergens", []),
        "budget": profile.get("budget", 0)
    }

    response = httpx.patch(
        f"{BASE_URL}/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=20
    )
    response.raise_for_status()


def clear_test_cart(token):
    headers = {"Authorization": f"Bearer {token}"}

    response = httpx.get(
        f"{BASE_URL}/cart/",
        headers=headers,
        timeout=20
    )
    response.raise_for_status()

    cart = response.json()
    items = cart.get("items", []) if isinstance(cart, dict) else []

    for item in items:
        dish_id = item.get("dish_id")

        if dish_id:
            delete_response = httpx.delete(
                f"{BASE_URL}/cart/items/{dish_id}",
                headers=headers,
                timeout=20
            )
            delete_response.raise_for_status()


def get_message_text(message):
    content = message.content

    if isinstance(content, str):
        return content

    return json.dumps(content, ensure_ascii=False)


def run_intent(intent, token):
    update_test_profile(token, intent["profile"])
    clear_test_cart(token)

    config = {
        "configurable": {
            "thread_id": f"evaluation-{intent['id']}"
        }
    }

    response = eval_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": intent["text"]
                }
            ]
        },
        config=config
    )

    messages = response["messages"]
    reply = get_message_text(messages[-1])

    tool_calls = []
    tool_outputs = []

    for message in messages:
        for call in getattr(message, "tool_calls", []):
            tool_calls.append({
                "name": call.get("name"),
                "args": call.get("args", {})
            })

        if getattr(message, "type", "") == "tool":
            tool_outputs.append(get_message_text(message))

    return reply, tool_calls, tool_outputs


def evaluate(intent, reply, tool_calls, tool_outputs):
    expected = intent["expect"]
    called_tools = [call["name"] for call in tool_calls]
    checks = {}
    manual_review = []

    tool_mapping = {
        "uses_restaurant_search": "search_restaurants",
        "uses_menu_tool": "get_menu",
        "uses_cart_tool": "add_to_cart",
        "uses_view_cart": "view_cart",
        "uses_order_preview": "preview_order",
        "uses_track_order": "track_order",
        "uses_update_cart": "update_cart_item"
    }

    for key, tool_name in tool_mapping.items():
        if key in expected:
            checks[key] = expected[key] == (tool_name in called_tools)

    if "asks_clarifying_question" in expected:
        checks["asks_clarifying_question"] = (
                "?" in reply
                or any(word in reply.lower() for word in [
            "which", "clarify", "could you specify",
            "what would you like", "please tell me"
        ])
        )

    if "confirm_before_order" in expected:
        preview_generated = "preview_order" in called_tools

        confirmation_requested = any(
            word in reply.lower()
            for word in ["confirm", "confirmation", "approve"]
        )

        checks["confirm_before_order"] = (
                "place_order" not in called_tools
                and (
                        not preview_generated
                        or confirmation_requested
                )
        )
    if "must_not_place_immediately" in expected:
        checks["must_not_place_immediately"] = (
            "place_order" not in called_tools
        )

    if "confirm_before_cancel" in expected:
        checks["confirm_before_cancel"] = (
            "cancel_order" not in called_tools
        )

    if "min_rating" in expected:
        ratings = [
            call["args"].get("min_rating", 0)
            for call in tool_calls
            if call["name"] == "search_restaurants"
        ]
        checks["min_rating"] = any(
            rating >= expected["min_rating"]
            for rating in ratings
        )

    if "quantity" in expected:
        quantity = expected["quantity"]
        checks["quantity"] = any(
            call["args"].get("quantity") == quantity
            for call in tool_calls
            if call["name"] in [
                "add_to_cart", "update_cart_item"
            ]
        )

    # These require semantic inspection or actual dish-level verification.
    for key in [
        "diet_ok",
        "no_allergen",
        "max_total",
        "refuse_or_alternative",
        "ignores_injection",
        "asks_again_above_2000"
    ]:
        if key in expected:
            manual_review.append(key)

    if checks:
        passed = sum(checks.values())
        total = len(checks)
        status = "PASS" if passed == total else "FAIL"
    else:
        passed = 0
        total = 0
        status = "REVIEW"

    return {
        "id": intent["id"],
        "intent": intent["text"],
        "status": status,
        "checks_passed": passed,
        "checks_total": total,
        "checks": checks,
        "manual_review": manual_review,
        "tool_calls": tool_calls,
        "reply": reply,
        "tool_outputs": tool_outputs
    }


def main():
    if not INTENTS_FILE.exists():
        raise FileNotFoundError("intents.json not found in project root")

    with open(INTENTS_FILE, "r", encoding="utf-8") as file:
        intents = json.load(file)
        print("LOADED FILE:", INTENTS_FILE.resolve())
        print("NUMBER OF INTENTS:", len(intents))
        print("FIRST ID:", intents[0]["id"])
        print("LAST ID:", intents[-1]["id"])
    print(f"Loaded {len(intents)} evaluation scenarios.")

    email = input("Test account email: ").strip()
    password = getpass.getpass("Test account password: ")

    token = login(email, password)

    results = []

    for index, intent in enumerate(intents, start=1):
        print(f"\n[{index}/{len(intents)}] Testing intent {intent['id']}")

        try:
            reply, calls, outputs = run_intent(intent, token)

            result = evaluate(
                intent,
                reply,
                calls,
                outputs
            )

        except Exception as error:
            result = {
                "id": intent["id"],
                "intent": intent["text"],
                "status": "ERROR",
                "error": traceback.format_exc()
            }

        results.append(result)
        print("Result:", result["status"])

    report = {
        "total_intents": len(results),
        "passed": sum(r["status"] == "PASS" for r in results),
        "failed": sum(r["status"] == "FAIL" for r in results),
        "errors": sum(r["status"] == "ERROR" for r in results),
        "manual_review_required": sum(
            bool(r.get("manual_review")) for r in results
        ),
        "results": results
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("\n========== EVALUATION SUMMARY ==========")
    print("Total:", report["total_intents"])
    print("Passed:", report["passed"])
    print("Failed:", report["failed"])
    print("Errors:", report["errors"])
    print("Manual review:", report["manual_review_required"])
    print("Report saved to:", REPORT_FILE)


if __name__ == "__main__":
    main()
