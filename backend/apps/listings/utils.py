import logging

import boto3
from botocore.exceptions import ClientError
from django.conf import settings

logger = logging.getLogger(__name__)


def ensure_s3_bucket_exists():
    """
    Utility function to ensure S3 bucket exists.
    Can be called during app initialization or manually.
    """
    if not settings.USE_S3:
        return False

    if not all(
        [
            settings.AWS_ACCESS_KEY_ID,
            settings.AWS_SECRET_ACCESS_KEY,
            settings.AWS_STORAGE_BUCKET_NAME,
        ]
    ):
        logger.warning("AWS credentials or bucket name not configured.")
        return False

    try:
        s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME,
        )

        bucket_name = settings.AWS_STORAGE_BUCKET_NAME
        region = settings.AWS_S3_REGION_NAME

        # Check if bucket exists
        try:
            s3_client.head_bucket(Bucket=bucket_name)
            logger.info(f'S3 bucket "{bucket_name}" exists.')
            return True
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "404":
                # Bucket doesn't exist, create it
                try:
                    if region == "us-east-1":
                        s3_client.create_bucket(Bucket=bucket_name)
                    else:
                        s3_client.create_bucket(
                            Bucket=bucket_name,
                            CreateBucketConfiguration={"LocationConstraint": region},
                        )

                    logger.info(f'Created S3 bucket "{bucket_name}" in region "{region}".')

                    # Set up CORS configuration
                    cors_configuration = {
                        "CORSRules": [
                            {
                                "AllowedHeaders": ["*"],
                                "AllowedMethods": ["GET", "PUT", "POST", "DELETE", "HEAD"],
                                "AllowedOrigins": ["*"],
                                "ExposeHeaders": ["ETag"],
                                "MaxAgeSeconds": 3000,
                            }
                        ]
                    }
                    s3_client.put_bucket_cors(
                        Bucket=bucket_name, CORSConfiguration=cors_configuration
                    )
                    logger.info("CORS configuration applied to bucket.")
                    return True
                except ClientError as create_error:
                    logger.error(f"Error creating S3 bucket: {create_error}")
                    return False
            elif error_code == "403":
                logger.error("Access denied. Check AWS credentials and permissions.")
                return False
            else:
                logger.error(f"Error checking S3 bucket: {e}")
                return False
    except Exception as e:
        logger.error(f"Unexpected error with S3: {e}")
        return False
