import os
import shutil
from pathlib import Path
# no need to run again this was for filtering the images i had

def keep_single_images(source_folder, destination_folder):
    """
    Keep only one copy of each image and create a new folder with single images.

    Args:
        source_folder (str): Path to the folder containing duplicate images
        destination_folder (str): Path to the new folder to store single images
    """

    # Create destination folder if it doesn't exist
    os.makedirs(destination_folder, exist_ok=True)

    # Dictionary to track base names and their corresponding files
    image_groups = {}

    # Get all files from source folder
    for filename in os.listdir(source_folder):
        file_path = os.path.join(source_folder, filename)

        # Skip directories
        if os.path.isdir(file_path):
            continue

        # Extract base name (e.g., "335_JPG" from "335_JPG.rf.2d5a2320148fecd3b0f14622b709383f.jpg")
        if '.' in filename:
            # Split by '.' and take the first part
            base_name = filename.split('.')[0]

            # Add to dictionary
            if base_name not in image_groups:
                image_groups[base_name] = []
            image_groups[base_name].append(filename)

    # Process each group of duplicates
    for base_name, files in image_groups.items():
        if files:
            # Choose the first file (you can modify this logic if needed)
            file_to_keep = files[0]
            source_file = os.path.join(source_folder, file_to_keep)

            # Create destination filename (use original base name with proper extension)
            file_ext = os.path.splitext(file_to_keep)[1]  # Get the extension
            dest_filename = f"{base_name}{file_ext}"
            dest_file = os.path.join(destination_folder, dest_filename)

            # Copy the file to destination
            shutil.copy2(source_file, dest_file)
            print(f"Copied: {file_to_keep} -> {dest_filename}")

    print(f"\nProcess completed! Single images saved to: {destination_folder}")
    print(f"Total unique images processed: {len(image_groups)}")


if __name__ == "__main__":
    # Configuration
    source_folder = "/run/media/silviya/Storage/check image proper/All_/Cheque Detection.v2i.yolov8/test/images/"  # Current directory, change this if needed
    destination_folder = "collected_check_images"  # Name of the new folder

    # Run the function
    keep_single_images(source_folder, destination_folder)