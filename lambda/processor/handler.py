import json
import logging

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client("s3")


def main(event, context):
    results = []

    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]

        logger.info(f"Processing s3://{bucket}/{key}")

        obj = s3_client.get_object(Bucket=bucket, Key=key)
        raw = obj["Body"].read().decode("utf-8").strip()

        parsed = parse_line(raw)
        logger.info(f"Parsed result: {json.dumps(parsed)}")
        results.append(parsed)

    return results


def parse_line(line: str) -> dict:
    fields = [f.strip() for f in line.split(",")]
    result = {}

    for field in fields:
        if "=" in field:
            key, _, value = field.partition("=")
            result[key.strip()] = value.strip()
        else:
            result.setdefault("values", []).append(field)

    return result
