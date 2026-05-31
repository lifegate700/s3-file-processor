import aws_cdk as cdk
from aws_cdk.assertions import Match, Template

from stacks.s3_lambda_stack import S3LambdaStack


def build_template():
    app = cdk.App()
    stack = S3LambdaStack(app, "TestStack")
    return Template.from_stack(stack)


def test_s3_bucket_is_versioned_and_encrypted():
    template = build_template()
    template.has_resource_properties(
        "AWS::S3::Bucket",
        {
            "VersioningConfiguration": {"Status": "Enabled"},
            "BucketEncryption": {
                "ServerSideEncryptionConfiguration": [
                    {"ServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}
                ]
            },
        },
    )


def test_bucket_blocks_all_public_access():
    template = build_template()
    template.has_resource_properties(
        "AWS::S3::Bucket",
        {
            "PublicAccessBlockConfiguration": {
                "BlockPublicAcls": True,
                "BlockPublicPolicy": True,
                "IgnorePublicAcls": True,
                "RestrictPublicBuckets": True,
            }
        },
    )


def test_bucket_policy_denies_non_tls():
    template = build_template()
    template.has_resource_properties(
        "AWS::S3::BucketPolicy",
        {
            "PolicyDocument": {
                "Statement": Match.array_with(
                    [
                        Match.object_like(
                            {
                                "Effect": "Deny",
                                "Condition": {"Bool": {"aws:SecureTransport": "false"}},
                            }
                        )
                    ]
                )
            }
        },
    )


def test_lambda_runtime_and_handler():
    template = build_template()
    template.has_resource_properties(
        "AWS::Lambda::Function",
        {
            "Runtime": "python3.12",
            "Handler": "handler.main",
            "Timeout": 30,
            "MemorySize": 128,
        },
    )


def test_one_lambda_function():
    template = build_template()
    template.resource_count_is("AWS::Lambda::Function", 2)  # 1 processor + 1 CDK auto-delete custom resource
