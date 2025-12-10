import boto3
import os

s3_client = boto3.client(
    "s3",
    endpoint_url=os.environ.get("AWS_ENDPOINT_URL", "http://localhost:4566"),
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

bucket_names = os.environ.get("S3_BUCKET_NAMES", "default-bucket").split(",")

# Create each bucket
for bucket_name in bucket_names:
    bucket_name = bucket_name.strip()  # Remove any whitespace
    try:
        s3_client.create_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' created successfully")
    except s3_client.exceptions.BucketAlreadyOwnedByYou:
        print(f"Bucket '{bucket_name}' already exists")
    except Exception as e:
        print(f"Error creating bucket '{bucket_name}': {str(e)}")