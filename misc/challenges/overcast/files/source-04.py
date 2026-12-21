import boto3
client = boto3.client(
    "s3",
    endpoint_url="http://34.156.99.40:21000",
    region_name="us-east-1",
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY,
    aws_session_token=SESSION_TOKEN,
)
print(client.list_objects_v2(Bucket="overcast-ops-tooling"))
