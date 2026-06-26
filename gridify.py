import json
import base64
import cv2
import numpy as np

import boto3
import uuid
from configparser import ConfigParser
import os

def apply_grid_overlay(img, grid_size=50, line_color=(0, 0, 0), thickness=1):
    """
    Applies the grid to the image
    """

    height, width, _ = img.shape
    
    # vertical grid lines
    for x in range(0, width, grid_size):
        cv2.line(img, (x, 0), (x, height), line_color, thickness)

    # horizontal grid lines
    for y in range(0, height, grid_size):
        cv2.line(img, (0, y), (width, y), line_color, thickness)

    return img


def lambda_handler(event, context):
    """
    Takes in an encoded image in the request body.
    Returns an encoded image with a grid overlay.
    """
    try:
        body = json.loads(event["body"])
        encoded_image = body["image"]
        grid_size = int(body.get("grid_size", 50))  # Default grid spacing of 50px

        # Decode the base64 image
        image_data = base64.b64decode(encoded_image)
        np_arr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)  # Load in color (for grid visibility)

        # Apply grid overlay
        grid_img = apply_grid_overlay(img, grid_size=grid_size)

        # Encode the processed image
        _, buffer = cv2.imencode(".png", grid_img)
        encoded_output = base64.b64encode(buffer).decode("utf-8")

        # Upload original image to s3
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