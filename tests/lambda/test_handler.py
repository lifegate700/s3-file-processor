import boto3
import pytest
from moto import mock_aws

import handler


def test_parse_line_key_value_pairs():
    result = handler.parse_line("name=Alice,age=30,city=London")
    assert result == {"name": "Alice", "age": "30", "city": "London"}


def test_parse_line_plain_csv():
    result = handler.parse_line("Alice,30,London")
    assert result == {"values": ["Alice", "30", "London"]}


def test_parse_line_mixed_format():
    result = handler.parse_line("name=Alice,30,city=London")
    assert result["name"] == "Alice"
    assert result["city"] == "London"
    assert "30" in result["values"]


def test_parse_line_trims_whitespace():
    result = handler.parse_line("name = Alice , age = 30")
    assert result == {"name": "Alice", "age": "30"}


@mock_aws
def test_main_reads_and_parses_file():
    s3 = boto3.client("s3", region_name="eu-west-1")
    bucket = "test-ingest-bucket"

    s3.create_bucket(
        Bucket=bucket,
        CreateBucketConfiguration={"LocationConstraint": "eu-west-1"},
    )
    s3.put_object(Bucket=bucket, Key="daily/report.txt", Body=b"name=Alice,age=30,city=London")

    event = {
        "Records": [
            {
                "s3": {
                    "bucket": {"name": bucket},
                    "object": {"key": "daily/report.txt"},
                }
            }
        ]
    }

    result = handler.main(event, {})

    assert len(result) == 1
    assert result[0]["name"] == "Alice"
    assert result[0]["age"] == "30"
    assert result[0]["city"] == "London"


@mock_aws
def test_main_handles_multiple_records():
    s3 = boto3.client("s3", region_name="eu-west-1")
    bucket = "test-ingest-bucket"

    s3.create_bucket(
        Bucket=bucket,
        CreateBucketConfiguration={"LocationConstraint": "eu-west-1"},
    )
    s3.put_object(Bucket=bucket, Key="file1.txt", Body=b"a=1,b=2")
    s3.put_object(Bucket=bucket, Key="file2.txt", Body=b"x=10,y=20")

    event = {
        "Records": [
            {"s3": {"bucket": {"name": bucket}, "object": {"key": "file1.txt"}}},
            {"s3": {"bucket": {"name": bucket}, "object": {"key": "file2.txt"}}},
        ]
    }

    result = handler.main(event, {})

    assert len(result) == 2
    assert result[0] == {"a": "1", "b": "2"}
    assert result[1] == {"x": "10", "y": "20"}
