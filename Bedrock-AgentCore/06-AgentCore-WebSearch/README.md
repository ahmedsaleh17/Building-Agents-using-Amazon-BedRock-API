# AgentCore Browser: WanderBot

This example builds **WanderBot**, a travel assistant that uses the Strands
`AgentCoreBrowser` tool to look up destination information on Wikivoyage. The
agent runs locally with the AgentCore development server or can be deployed to
Amazon Bedrock AgentCore Runtime.

## What the example does

When a user asks about a destination, WanderBot is instructed to:

1. Open `en.wikivoyage.org/wiki/<DestinationName>` in its browser.
2. Read the page, focusing on highlights, neighborhoods, and practical tips.
3. Summarize the information and tell the user it came from Wikivoyage.

The application uses:

- **Strands Agents SDK** to run the agent and its tool-use loop.
- **Amazon Bedrock** with `us.amazon.nova-2-lite-v1:0` as the language model.
- **Strands AgentCore Browser** as the agent's live browser tool.
- **Amazon Bedrock AgentCore Runtime** to expose the `invoke` entry point.

The browser is created for each invocation with a 600-second session timeout.
The application reads the user's prompt from the `message` field; if it is
missing, it uses `"Hello!"`.

## Project files

- `agentcore-search.py` — agent, browser configuration, prompt, and runtime entry
  point.
- `requirements.txt` — Python dependencies.
- `.bedrock_agentcore.yaml` — AgentCore CLI configuration. The current
  configuration names the agent `agentcorebrowser` and uses `us-east-1`.

## Prerequisites

- Python 3.11 and `pip`.
- AWS credentials configured for the account and region used by the project.
- Access to invoke the configured Amazon Bedrock model.
- The AgentCore starter toolkit CLI.

## Install

Run these commands from this directory:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install bedrock-agentcore-starter-toolkit
```

Check that the CLI is available:

```bash
agentcore --help
```

## Run locally

Start the local AgentCore development server:

```bash
agentcore dev
```

In another terminal, invoke the agent with a destination question:

```bash
agentcore invoke --dev '{"message": "What should I see and know before visiting Kyoto?"}'
```

Try another destination:

```bash
agentcore invoke --dev '{"message": "Give me highlights and practical tips for visiting Lisbon."}'
```

The local run needs valid AWS credentials and model access. The browser tool
also needs network access to Wikivoyage.

## Deploy

Once the local invocation works, deploy the configured agent:

```bash
agentcore deploy
```

Invoke the deployed runtime:

```bash
agentcore invoke '{"message": "What are some highlights of visiting Rome?"}'
```

## How the code is wired

`agentcore-search.py` creates a `BedrockAgentCoreApp`, configures a
`BedrockModel`, and registers an asynchronous `invoke` entry point with
`@app.entrypoint`. For each request, the entry point creates an
`AgentCoreBrowser`, passes its `browser` tool to a Strands `Agent`, and returns
the agent's response. Running the file directly starts the runtime with
`app.run()`.

The system prompt limits the requested research source to Wikivoyage and asks
the agent to attribute its information. The browser and prompt do not guarantee
that every response will be complete or current; verify important travel
details with authoritative sources before relying on them.