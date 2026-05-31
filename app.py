#!/usr/bin/env python3
import aws_cdk as cdk
from stacks.s3_lambda_stack import S3LambdaStack

app = cdk.App()

S3LambdaStack(
    app,
    "S3FileProcessorStack",
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "eu-west-1",
    ),
)

app.synth()
