import boto3
import uuid

# --- CONFIGURATION (PASTE KEYS HERE) ---
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")

# Since you are in India, let's FORCE Mumbai to fix the error
REGION_NAME = os.getenv("AWS_REGION")

def create_robust_bucket():
    # 1. Connect to AWS S3
    s3 = boto3.client('s3', 
                      aws_access_key_id=AWS_ACCESS_KEY, 
                      aws_secret_access_key=AWS_SECRET_KEY, 
                      region_name=REGION_NAME)

    # 2. Generate Unique Name
    random_id = str(uuid.uuid4())[:8]
    bucket_name = f"safeguard-anant-{random_id}"

    print(f"🔄 Attempting to create bucket: {bucket_name} in {REGION_NAME}...")

    try:
        if REGION_NAME == "us-east-1":
            # USA Standard Creation
            s3.create_bucket(Bucket=bucket_name)
        else:
            # Mumbai/Other Regions require this specific configuration
            s3.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={'LocationConstraint': REGION_NAME}
            )
        
        print("\n" + "="*40)
        print("✅ SUCCESS! BUCKET CREATED.")
        print(f"➡️  Your Bucket Name is: {bucket_name}")
        print("="*40 + "\n")
        print("⚠️  IMPORTANT: Now update your main safeguard.py:")
        print(f'   BUCKET_NAME = "{bucket_name}"')
        print(f'   REGION_NAME = "{REGION_NAME}"')
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    create_robust_bucket()