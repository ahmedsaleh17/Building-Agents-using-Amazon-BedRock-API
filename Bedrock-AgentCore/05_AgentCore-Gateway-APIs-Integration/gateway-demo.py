"""WanderBot - AgentCore Gateway demo (SigV4-signed MCP client)."""

import logging

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp.mcp_client import MCPClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("WanderBot.AgentCoreGateway")

app = BedrockAgentCoreApp()
model = BedrockModel(model_id="us.amazon.nova-2-lite-v1:0")

REGION = "us-east-1"
GATEWAY_ENDPOINT = "https://wanderbot-gateway-jg1eutvyj0.gateway.bedrock-agentcore.us-east-1.amazonaws.com/mcp"

# No hardcoded tool names: the model gets the real names and schemas from the Gateway.
SYSTEM_PROMPT = """You are WanderBot, the AI travel assistant for Horizon Travel.

You have access to tools via the AgentCore Gateway:
- get_booking(booking_ref)          : Retrieve a booking by reference (e.g. BK-1001)
- list_bookings_by_email(email)     : List all bookings for a customer email

Use these tools to help customers with their flight bookings.
Present results clearly and ask clarifying questions when needed."""


def build_gateway_client() -> MCPClient:
    # Signs every request with SigV4, service name "bedrock-agentcore".
    return MCPClient(
        lambda: aws_iam_streamablehttp_client(
            endpoint=GATEWAY_ENDPOINT,
            aws_region=REGION,
            aws_service="bedrock-agentcore",
        )
    )


@app.entrypoint
def invoke(payload: dict, context=None) -> dict:
    user_message = (payload or {}).get("message") or (payload or {}).get("prompt")
    if not user_message:
        return {"error": "Missing 'message' in payload"}

    logger.info("User: %s", user_message[:80])

    try:
        with build_gateway_client() as client:
            tools = client.list_tools_sync()
            logger.info("Discovered %d tools: %s", len(tools), [t.tool_name for t in tools])

            agent = Agent(model=model, system_prompt=SYSTEM_PROMPT, tools=tools)
            response = agent(user_message)

        return {"result": str(response)}
    except Exception:
        logger.exception("Invocation failed")
        return {"error": "Internal error. Check runtime logs."}


if __name__ == "__main__":
    app.run()