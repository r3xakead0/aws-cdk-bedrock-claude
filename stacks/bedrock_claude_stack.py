from aws_cdk import (
    CfnOutput,
    Duration,
    RemovalPolicy,
    Stack,
    aws_apigateway as apigw,
    aws_iam as iam,
    aws_lambda as _lambda,
    aws_s3 as s3,
    aws_s3_deployment as s3deploy,
)
from constructs import Construct

class BedrockClaudeStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        model_id = (
            self.node.try_get_context("modelId")
            or "anthropic.claude-3-5-sonnet-20240620-v1:0"
        )
        model_arn = f"arn:aws:bedrock:{self.region}::foundation-model/{model_id}"

        # === Lambda que invoca Bedrock (Claude) ===
        fn = _lambda.Function(
            self,
            "ClaudeChatFn",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=_lambda.Code.from_asset("lambda/chat"),
            timeout=Duration.seconds(30),
            environment={
                "MODEL_ID": model_id,
                "MAX_TOKENS": "512",
                "TEMPERATURE": "0.2",
            },
        )

        # Permiso para invocar Bedrock (modelo específico)
        fn.add_to_role_policy(
            iam.PolicyStatement(
                actions=[
                    "bedrock:InvokeModel",
                    "bedrock:InvokeModelWithResponseStream",
                ],
                resources=[
                    # Limitar al modelo específico
                    model_arn,
                ],
            )
        )

        # === API Gateway (REST) delante de Lambda ===
        api = apigw.LambdaRestApi(
            self,
            "ClaudeChatApi",
            handler=fn,
            proxy=False,
            deploy_options=apigw.StageOptions(stage_name="prod"),
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=["POST", "OPTIONS"],
                allow_headers=apigw.Cors.DEFAULT_HEADERS,
            ),
        )
        chat_res = api.root.add_resource("chat")
        chat_res.add_method("POST")

        CfnOutput(self, "ApiUrl", value=f"{api.url}chat")

        # === Sitio estático (opcional) ===
        site_bucket = s3.Bucket(
            self,
            "ClaudeChatSite",
            website_index_document="index.html",
            public_read_access=True,
            block_public_access=s3.BlockPublicAccess(
                block_public_policy=False,
                block_public_acls=False,
                ignore_public_acls=False,
                restrict_public_buckets=False,
            ),
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        s3deploy.BucketDeployment(
            self,
            "DeploySite",
            sources=[s3deploy.Source.asset("frontend")],
            destination_bucket=site_bucket,
        )

        CfnOutput(self, "WebsiteUrl", value=site_bucket.bucket_website_url)
