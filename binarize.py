import json
import base64
import cv2
import numpy as np
from io import BytesIO
import boto3
import uuid
from configparser import ConfigParser
import os

def lambda_handler(event, context):
    """
    Takes in an encoded image in the request body.
    Returns an encoded binarized image.
    """
    
    try:
        body = json.loads(event["body"])
        encoded_image = body["image"]

        # Decode the base64 image
        image_data = base64.b64decode(encoded_image)
        np_arr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_GRAYSCALE)

        # Apply binarization
        _, binarized_img = cv2.threshold(img, 105, 255, cv2.THRESH_BINARY)

        # Encode the processed image
        _, buffer = cv2.imencode(".png", binarized_img)
        encoded_output = base64.b64encode(buffer).decode("utf-8")

        # Upload to s3
        config_file = 'finalproject-config.ini'
        os.environ['AWS_SHARED_CREDENTIALS_FILE'] = config_file
        configur = ConfigParser()
        configur.read(config_file)
        s3_profile = 's3readwrite'
        boto3.setup_default_session(profile_name=s3_profile)
        s3 = boto3.resource('s3')
        bucketname = configur.get('s3', 'bucket_name')
        bucket = s3.Bucket(bucketname)

        local_filename = "/tmp/data.png"

        with open(local_filename, "wb") as f:
            f.write(base64.b64decode(encoded_image))
            f.close()

        bucketkey = "final_project/" + str(uuid.uuid4()) + ".png"

        bucket.upload_file(local_filename, 
                      bucketkey, 
                      ExtraArgs={
                        'ACL': 'public-read',
                        'ContentType': 'image/png'
                      })


        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"processed_image": encoded_output}),
        }
    
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }
