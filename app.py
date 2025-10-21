#!/usr/bin/env python3
import os
import aws_cdk as cdk
from stacks.bedrock_claude_stack import BedrockClaudeStack

app = cdk.App()

region = os.environ.get("CDK_DEFAULT_REGION", "us-east-1")
account = os.environ.get("CDK_DEFAULT_ACCOUNT")

BedrockClaudeStack(
    app,
    "BedrockClaudeDemo",
    env=cdk.Environment(account=account, region=region),
)

app.synth()
