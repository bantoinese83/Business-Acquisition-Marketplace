import boto3
from botocore.exceptions import ClientError
from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Creates S3 bucket if it does not exist"

    def handle(self, *args, **options):
        if not settings.USE_S3:
            self.stdout.write(self.style.WARNING("S3 is not enabled. Set USE_S3=True in settings."))
            return

        if not all(
            [
                settings.AWS_ACCESS_KEY_ID,
                settings.AWS_SECRET_ACCESS_KEY,
                settings.AWS_STORAGE_BUCKET_NAME,
            ]
        ):
            self.stdout.write(
                self.style.ERROR("AWS credentials or bucket name not configured in settings.")
            )
            return

        s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME,
        )

        bucket_name = settings.AWS_STORAGE_BUCKET_NAME
        region = settings.AWS_S3_REGION_NAME

        try:
            # Check if bucket exists
            s3_client.head_bucket(Bucket=bucket_name)
            self.stdout.write(self.style.SUCCESS(f'Bucket "{bucket_name}" already exists.'))
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "404":
                # Bucket doesn't exist, create it
                try:
                    if region == "us-east-1":
                        # us-east-1 doesn't support LocationConstraint
                        s3_client.create_bucket(Bucket=bucket_name)
                    else:
                        s3_client.create_bucket(
                            Bucket=bucket_name,
                            CreateBucketConfiguration={"LocationConstraint": region},
                        )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Successfully created bucket "{bucket_name}" in region "{region}".'
                        )
                    )

                    # Set up CORS configuration for web access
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
                    self.stdout.write(self.style.SUCCESS("CORS configuration applied to bucket."))

                except ClientError as create_error:
                    self.stdout.write(self.style.ERROR(f"Error creating bucket: {create_error}"))
            elif error_code == "403":
                self.stdout.write(
                    self.style.ERROR("Access denied. Check your AWS credentials and permissions.")
                )
            else:
                self.stdout.write(self.style.ERROR(f"Error checking bucket: {e}"))
