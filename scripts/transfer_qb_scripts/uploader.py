#!usr/bin/env python3
import requests
import os

# --- Configuration ---
# Apps Script URL
GDRIVE_URL = "https://script.google.com/macros/s/AKfycbwi5m8YhbdNfGkdxMxtK7C-3H9x03aL2wwpTP0DlnITID-rvsOioMiQb-dk8_l046xT/exec"

# The folder where files are dropped
UPLOAD_FOLDER = os.getenv('DUMP_ATTACHMENTS_DIR') 

# --- End Configuration ---

def upload_file(file_path):
    """Uploads a single file to Google Drive and returns True on success."""
    file_name = os.path.basename(file_path)
    url_with_filename = f"{GDRIVE_URL}?filename={file_name}"
    
    print(f"Attempting to upload: {file_name}...")
    
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        
        headers = {"Content-Type": "application/octet-stream"}
        response = requests.post(url_with_filename, data=data, headers=headers)
        response.raise_for_status() # Check for HTTP errors (like 404, 500)

        # Check for the specific success message from your Apps Script
        if "Uploaded & Overwritten" in response.text:
            print(f"SUCCESS: {response.text}")
            return True
        else:
            print(f"FAIL: Upload failed (server error): {response.text}")
            return False
            
    except Exception as e:
        print(f"FAIL: Upload failed (script error): {file_name} -> {e}")
        return False

# --- Main Script Logic ---
def main():
    print(f"Start UPLOADS!")

    # 1. Get all files in the current folder
    try:
        all_files_in_folder = [f for f in os.listdir(UPLOAD_FOLDER) if os.path.isfile(os.path.join(UPLOAD_FOLDER, f))]
    except Exception as e:
        print(f"Error: Cannot read folder: {e}")
        return
    print(f"Found {len(all_files_in_folder)} new files to upload: {all_files_in_folder}")

    # 2. If no files -> Exit.
    if not all_files_in_folder:
        print("No new files to upload. Exiting.")
        return  

    # 3. Upload each file
    success_count = 0
    for file_name in all_files_in_folder:
        file_path = os.path.join(UPLOAD_FOLDER, file_name)
        
        if upload_file(file_path):
            success_count += 1
            
    print(f"--- Upload check finished. Successfully uploaded {success_count} / {len(all_files_in_folder)} files. ---")

if __name__ == "__main__":
    main()

######### Archive #########################

# def get_processed_files():
#     """Reads the public log file and returns a set of filenames."""
#     if not os.path.exists(PROCESSED_LOG):
#         return set() # Return an empty set if the log doesn't exist
    
#     with open(PROCESSED_LOG, "r") as f:
#         # Read all lines, strip whitespace, and filter out empty lines
#         return set(line.strip() for line in f if line.strip())

# --------------------------------------

# def log_processed_file(file_name):
#     """Appends a new filename to the public processed log."""
#     with open(PROCESSED_LOG, "a") as f:
#         f.write(file_name + "\n")

# -------------------------------------

# import requests

# WEB_APP_URL = "https://script.google.com/macros/s/AKfycbzbnaaFid6sJei7dY8YnqoKKFOig4dUErfBczTSD6dUl83Ol4ActymR8M8pyynRyuvuKQ/exec"
# def upload_file(file_path):
#     with open(file_path, "rb") as f:
#         headers = {"Content-Type": "text/plain"}  # or "application/octet-stream" for any file type
#         response = requests.post(WEB_APP_URL, data=f.read(), headers=headers)
#         print(response.text)

# upload_file("nameFile.txt")

# ---------------------------------------

#Friday Nov07 update

# import requests
# import os # Import the 'os' module to get the filename
# from datetime import datetime

# url = "https://script.google.com/macros/s/AKfycbwi5m8YhbdNfGkdxMxtK7C-3H9x03aL2wwpTP0DlnITID-rvsOioMiQb-dk8_l046xT/exec"
# file_path = "nameFile2.txt"
# file_name = os.path.basename(file_path)
# url_with_filename = f"{url}?filename={file_name}"

# with open(file_path, "rb") as f:
#     data = f.read()

# # Add a timestamp to the filename before upload
# # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
# headers = {"Content-Type": "application/octet-stream"}
# response = requests.post(url_with_filename, data=data, headers=headers)
# print(response.text)

# # print(f"[{timestamp}] Upload result: {response.text}")

########## End of Archive ################
