import boto3
from botocore.config import Config
from django.conf import settings


def get_r2_client():
    return boto3.client(
        's3',
        endpoint_url=settings.R2_ENDPOINT_URL,
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        config=Config(signature_version='s3v4'),
        region_name='auto',
    )


def generate_presigned_upload_url(key, content_type, expires_in=3600):
    client = get_r2_client()
    url = client.generate_presigned_url(
        'put_object',
        Params={
            'Bucket': settings.R2_BUCKET_NAME,
            'Key': key,
            'ContentType': content_type,
        },
        ExpiresIn=expires_in,
    )
    return url


def generate_presigned_download_url(key, expires_in=3600):
    client = get_r2_client()
    url = client.generate_presigned_url(
        'get_object',
        Params={
            'Bucket': settings.R2_BUCKET_NAME,
            'Key': key,
        },
        ExpiresIn=expires_in,
    )
    return url


def upload_file_to_r2(local_path, key, content_type='application/octet-stream'):
    client = get_r2_client()
    client.upload_file(
        local_path,
        settings.R2_BUCKET_NAME,
        key,
        ExtraArgs={'ContentType': content_type},
    )


def delete_file_from_r2(key):
    client = get_r2_client()
    client.delete_object(Bucket=settings.R2_BUCKET_NAME, Key=key)


def list_files_in_r2(prefix):
    client = get_r2_client()
    response = client.list_objects_v2(Bucket=settings.R2_BUCKET_NAME, Prefix=prefix)
    return response.get('Contents', [])
