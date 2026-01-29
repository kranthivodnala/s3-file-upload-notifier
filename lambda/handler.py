import boto3
import os
import urllib.parse

s3 = boto3.client("s3")
sns = boto3.client("sns")

SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]
URL_EXPIRY = int(os.environ.get("URL_EXPIRY", "86400"))  # 24 hrs

def lambda_handler(event, context):
    # 1. Extract S3 info from event
    record = event["Records"][0]
    bucket = record["s3"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

    # 2. Generate presigned URL
    presigned_url = s3.generate_presigned_url(
        ClientMethod="get_object",
        Params={
            "Bucket": bucket,
            "Key": key
        },
        ExpiresIn=URL_EXPIRY
    )

    # 3. Prepare message
    subject = "New Report Uploaded"
    message = (
        f"A new report has been uploaded.\n\n"
        f"Bucket: {bucket}\n"
        f"File: {key}\n\n"
        f"Access link (expires in {URL_EXPIRY // 3600} hrs):\n"
        f"{presigned_url}"
    )

    # 4. Send via SNS
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=subject,
        Message=message
    )

    return {
        "status": "SUCCESS",
        "bucket": bucket,
        "key": key
    }