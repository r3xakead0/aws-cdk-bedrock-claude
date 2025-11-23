# Bedrock Claude Demo (AWS CDK / Python)

Reference project exposing a chat interface with Amazon Bedrock (Claude 3.5 Sonnet) using AWS Lambda, Amazon API Gateway, and a static website hosted in Amazon S3. It includes a small SPA to interact with the model directly from the browser.

## Architecture

![chat diagram architecture](chat_architecture.png)

Key components of the repository:

- `app.py`: Initializes the CDK application and creates the `BedrockClaudeStack`.
- `stacks/bedrock_claude_stack.py`: Defines the Lambda function, API Gateway, and S3 bucket.
- `lambda/chat/index.py`: Handler that invokes the Bedrock model.
- `frontend/`: Contains `index.html` and `app.js` for the UI.

## Prerequisites

- AWS CLI configured (`aws configure`) with credentials capable of deploying CDK.
- Bedrock model access enabled in your AWS account and region.
- Python 3.10+ and Node.js.
- [UV](https://github.com/astral-sh/uv) installed (`curl -LsSf https://astral.sh/uv/install.sh | sh`).
- AWS CDK v2 (`npm install -g aws-cdk` or use `npx aws-cdk`).

> **Recommended region:** `us-east-1`, where Claude 3.5 Sonnet is usually available.

## Local Setup

```bash
# Create virtual environment with uv
uv venv

# Activate virtual environment
source .venv/bin/activate

# Install project dependencies using uv
uv sync

# Deactivate virtual environment
deactivate
```

## Deploying with CDK

1. **Bootstrap** (only once per account and region):
   ```bash
   cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION
   ```

2. **Synthesize** to validate the template:
   ```bash
   cdk synth
   ```

3. **Deploy**:
   ```bash
   cdk deploy \
     -c modelId=anthropic.claude-3-5-sonnet-20240620-v1:0  # optional, see Configuration
   ```

After deployment you will get two outputs:
- `ApiUrl`: HTTPS endpoint (includes `/chat`).
- `WebsiteUrl`: Public URL of the static site in S3.

## Using the Frontend

1. Open `WebsiteUrl` in your browser (or `frontend/index.html` locally for testing).
2. Paste the `ApiUrl` into the “API URL” field and click **Save**.
3. Optionally, add a “System prompt”.
4. Type your message and click **Send**.

   ![chat demo](chat_web.png)

5. The response will appear in the lower panel.

    Example:

    ```bash
    Yes, I'm familiar with buckets in various contexts. The term "bucket" can have different meanings depending on the context:
    
    1. In everyday usage, a bucket is a container used for carrying or storing liquids or other materials.
    
    2. In computer science and cloud computing:
      - A bucket is a fundamental container for storing data in object storage services like Amazon S3 (Simple Storage Service).
      - It's used to organize and control access to data objects.
    
    3. In data structures, a bucket is a container that can hold multiple items, often used in hash tables or for sorting algorithms (e.g., bucket sort).
    
    4. In statistics and data analysis, data can be grouped into "buckets" or ranges for easier analysis or visualization.
    
    5. In project management, "bucket" might refer to a category or group of related tasks or resources.
    
    Given that you're asking about buckets in the context of an AWS expert, I assume you're most likely referring to S3 buckets or similar cloud storage concepts. If you have a more specific question about buckets in a particular context, please feel free to ask.
    ```

> The API URL is stored in `localStorage` under the key `claude_api`.

## Model Configuration

- Default value: `anthropic.claude-3-5-sonnet-20240620-v1:0`.
- You can override it at deploy time:

  ```bash
  cdk deploy -c modelId=<model-id-with-v1:0-suffix:0>
  ```

The value is used for:
- Environment variable `MODEL_ID` in the Lambda function (`lambda/chat/index.py`).
- The IAM policy that allows `bedrock:InvokeModel`.

If the model does not match or you do not have approved access, you will see `AccessDeniedException` or `ValidationException` errors.

## Lambda Configuration

In `stacks/bedrock_claude_stack.py` you can adjust:
- `MAX_TOKENS` (default `512`).
- `TEMPERATURE` (default `0.2`).

After modifying them, run `cdk deploy` again.

## Quick Tests

Unit tests for the handler are located in `tests/test_handler.py`.

```bash
# Verify that the Python code compiles
uv run python -m compileall app.py stacks lambda

# Run unit tests for the Lambda handler
uv run python -m unittest discover -s tests

# Test the endpoint directly
curl -X POST "$API_URL"\
  -H "Content-Type: application/json"\
  -d '{"prompt": "Hi Claude, can you summarize AWS CDK?"}'
```

## Troubleshooting

- **AccessDeniedException when invoking the model**
  - Check that you deployed with the correct `-c modelId`.
  - Ensure the model is enabled in the selected region.

- **ValidationException: model identifier invalid**
  - Include the `-v1:0` suffix in the identifier.
  - Confirm that the model exists in the deployment region.

- **CORS issues when calling from the browser**
  - The API allows `POST` and `OPTIONS` from any origin. If you change the method, update `allow_methods` accordingly.

## Cleanup

To avoid charges, destroy the resources when you are done:

```bash
cdk destroy
```

The S3 bucket is automatically deleted thanks to `auto_delete_objects=True` and `RemovalPolicy.DESTROY`.

## Suggested Roadmap

- Protect the API with IAM, API Keys, or Amazon Cognito.
- Add streaming support (the IAM policy already allows it).
- Publish the frontend behind CloudFront with a custom TLS certificate.
