import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile
from typing import Optional
import uuid
import os
from ..config import settings

class S3Service:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
        self.bucket_name = settings.s3_bucket_name
    
    async def upload_profile_picture(self, file: UploadFile, user_id: str) -> Optional[str]:
        """Upload a profile picture to S3 and return the URL."""
        try:
            # Validate file type
            allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if file.content_type not in allowed_types:
                raise ValueError(f"File type {file.content_type} not allowed")
            
            # Generate unique filename
            file_extension = os.path.splitext(file.filename)[1] if file.filename else '.jpg'
            filename = f"profile-pictures/{user_id}/{uuid.uuid4()}{file_extension}"
            
            # Upload file
            file_content = await file.read()
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=filename,
                Body=file_content,
                ContentType=file.content_type,
                ACL='public-read'  # Make publicly accessible
            )
            
            # Return public URL
            url = f"https://{self.bucket_name}.s3.{settings.aws_region}.amazonaws.com/{filename}"
            return url
            
        except ClientError as e:
            print(f"S3 upload error: {e}")
            return None
        except Exception as e:
            print(f"Upload error: {e}")
            return None
    
    def delete_file(self, file_url: str) -> bool:
        """Delete a file from S3 given its URL."""
        try:
            # Extract key from URL
            key = file_url.split(f"{self.bucket_name}.s3.{settings.aws_region}.amazonaws.com/")[1]
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return True
            
        except Exception as e:
            print(f"S3 delete error: {e}")
            return False
    
    def generate_presigned_url(self, key: str, expiration: int = 3600) -> Optional[str]:
        """Generate a presigned URL for private file access."""
        try:
            response = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': key},
                ExpiresIn=expiration
            )
            return response
        except ClientError as e:
            print(f"Presigned URL error: {e}")
            return None

# Global S3 service instance
s3_service = S3Service()
