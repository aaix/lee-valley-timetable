import io
from os import environ

import boto3

ACCESS_KEY_ID = environ["R2_ACCESS_KEY_ID"]
SECRET_ACCESS_KEY = environ["R2_SECRET_ACCESS_KEY"]
ENDPOINT_URL = environ["R2_ENDPOINT_URL"]


s3 = boto3.client(
    service_name="s3",
    endpoint_url=ENDPOINT_URL,
    aws_access_key_id=ACCESS_KEY_ID,
    aws_secret_access_key=SECRET_ACCESS_KEY,
    region_name="auto",
)


def put_file(bucket: str, location: str, data: io.BytesIO, content_type: str) -> None:
    s3.upload_fileobj(
        data,
        Bucket=bucket,
        Key=location,
        ExtraArgs={
            "ContentType": content_type,
        }
    )
    print(f"Uploaded {content_type} to {bucket} at {location}")