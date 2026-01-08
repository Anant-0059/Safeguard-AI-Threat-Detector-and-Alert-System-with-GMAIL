import boto3

# --- CREDENTIALS ---
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
REGION_NAME = os.getenv("AWS_REGION")

# --- THE LONG ID YOU COPIED ---
# It looks like: arn:aws:sns:ap-south-1:123456789:SafeGuard-Mumbai
# Just delete the colon and everything after "Mumbai"
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")

def test_connection():
    print(f"📡 Connecting to AWS SNS in {REGION_NAME}...")
    
    # 1. Connect
    sns = boto3.client('sns', 
                       aws_access_key_id=AWS_ACCESS_KEY, 
                       aws_secret_access_key=AWS_SECRET_KEY, 
                       region_name=REGION_NAME)

    # 2. Try to Send
    try:
        response = sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Message="This is a TEST alert from your Python Code. If you read this, we are winning.",
            Subject="🚀 Connection Success"
        )
        print("\n✅ SUCCESS! AWS accepted the message.")
        print(f"Message ID: {response['MessageId']}")
        print("Check your inbox (AND SPAM FOLDER) now.")
        
    except Exception as e:
        print(f"\n❌ FAILED. Error details below:")
        print(e)

if __name__ == "__main__":
    test_connection()