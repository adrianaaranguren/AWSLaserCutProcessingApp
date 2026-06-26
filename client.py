import requests
import base64


BINARIZE_API_URL = "https://7j1v8xslf3.execute-api.us-east-2.amazonaws.com/prod/binarize"
GRAYSCALE_API_URL = "https://7j1v8xslf3.execute-api.us-east-2.amazonaws.com/prod/grayscale"
GRIDIFY_API_URL = "https://7j1v8xslf3.execute-api.us-east-2.amazonaws.com/prod/gridify"


def encode_image(image_path):
    """Encode image to a base64 string."""
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode("utf-8")
    except FileNotFoundError:
        print(f"Error: File '{image_path}' not found.")
        return None


def decode_and_save_image(base64_string, output_path):
    """Decode image as an image file."""
    image_data = base64.b64decode(base64_string)
    with open(output_path, "wb") as out_file:
        out_file.write(image_data)
    print(f"Saved image as {output_path}")


def process_image(image_path, api_url, output_filename):
    """Send an image to the specified API url and process the response."""
    encoded_image = encode_image(image_path)
    if encoded_image is None:
        return
    
    payload = {"image": encoded_image}
    response = requests.post(api_url, json=payload)
    
    if response.status_code == 200:
        response_json = response.json()
        processed_image_base64 = response_json.get("processed_image")
        
        if processed_image_base64:
            decode_and_save_image(processed_image_base64, output_filename)
            print("Image processed successfully!")
        else:
            print("Error: No image data received.")
    else:
        print(f"Error: {response.status_code}, {response.text}")


def main():
    while True:
        print("\nImage Processing Client")
        print("0 - Exit")
        print("1 - Binarize Image")
        print("2 - Grayscale Image")
        print("3 - Gridify Image")
        
        choice = input("Enter your choice: ")
        
        if choice == "0":
            print("Exiting...")
            break
        elif choice in ["1", "2", "3"]:
            image_path = input("Enter the name of the PNG file: ")
            if not image_path.lower().endswith(".png"):
                print("Error: Please provide a PNG file.")
                continue
            
            if choice == "1":
                process_image(image_path, BINARIZE_API_URL, "binarized_output.png")
            elif choice == "2":
                process_image(image_path, GRAYSCALE_API_URL, "grayscale_output.png")
            elif choice == "3":
                process_image(image_path, GRIDIFY_API_URL, "gridify_output.png")
        else:
            print("Invalid choice. Please enter 0, 1, 2, or 3.")

if __name__ == "__main__":
    main()
