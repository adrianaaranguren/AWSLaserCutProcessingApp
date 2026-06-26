To setup the server, create an AWS API Gateway. 
The API Gateway has the following endpoints:

POST /binarize (binarize.py)
POST /grayscale (grayscale.py)
POST /gridify (gridify.py)

For each endpoint, connect an AWS Lambda function with the code from
the corresponding Python file. Make sure the function environment is
Python 3.9. We tried with newer versions of Python but some of the 
dependencies did not work. Switch the timeout to 1 minute. Create a
layer containing numpy and cv2 which can be installed using the 
following command:

pip3 install numpy opencv-python-headless -t .

Each lambda function will need a config file in the format of the 
provided file finalproject-config.ini. The config file contains the
name of the bucket to store the images, the region of the bucket, and
credentials to an IAM permission that must contain readwrite permissions
to the bucket (much like project 1).

The client (client.py) can be run in any Python environment.