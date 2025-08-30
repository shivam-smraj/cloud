# generate_data.py

import os
import json
from datetime import datetime

# --- CONFIGURATION ---
# The root directory containing all your subject folders.
# Make sure this script is in the parent directory of this folder.
ROOT_DIR = '1st_year'
OUTPUT_FILE = 'data.json'
# ---------------------

def format_size(size_bytes):
    """Converts bytes into a human-readable format (KB, MB, GB)."""
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB")
    i = 0
    while size_bytes >= 1024 and i < len(size_name) - 1:
        size_bytes /= 1024.0
        i += 1
    return f"{size_bytes:.2f} {size_name[i]}"

def generate_file_data(root_path):
    """
    Scans the directory structure and generates a dictionary
    with subjects as keys and lists of file information as values.
    """
    all_subjects_data = {}

    if not os.path.isdir(root_path):
        print(f"Error: The specified root directory '{root_path}' does not exist.")
        return None

    # Get the list of top-level directories (these are the subjects)
    try:
        subject_folders = [d for d in os.listdir(root_path) if os.path.isdir(os.path.join(root_path, d))]
    except FileNotFoundError:
        print(f"Error: Cannot access directory '{root_path}'.")
        return None

    print(f"Found {len(subject_folders)} potential subject folders.")

    for subject_name in subject_folders:
        print(f"-> Processing subject: {subject_name}")
        subject_path = os.path.join(root_path, subject_name)
        
        file_list = []
        
        # Walk through all subdirectories and files for the current subject
        for dirpath, _, filenames in os.walk(subject_path):
            for filename in filenames:
                # Ignore system files like .DS_Store
                if filename.startswith('.'):
                    continue

                full_path = os.path.join(dirpath, filename)
                
                # This creates the path relative to the ROOT_DIR, e.g., "Engineering Physics/Notes/Unit1.pdf"
                relative_path = os.path.relpath(full_path, root_path)
                
                # IMPORTANT: Ensure paths use forward slashes for web URLs
                relative_path = relative_path.replace(os.sep, '/')
                
                try:
                    stats = os.stat(full_path)
                    file_info = {
                        "fileName": filename,
                        "relativePath": relative_path,
                        "size": format_size(stats.st_size),
                        "modifiedDate": datetime.fromtimestamp(stats.st_mtime).isoformat()
                    }
                    file_list.append(file_info)
                except Exception as e:
                    print(f"Could not process file {full_path}: {e}")

        all_subjects_data[subject_name] = file_list

    return all_subjects_data

if __name__ == "__main__":
    print("Starting data generation process...")
    final_data = generate_file_data(ROOT_DIR)

    if final_data:
        try:
            with open(OUTPUT_FILE, 'w') as f:
                json.dump(final_data, f, indent=4)
            print(f"\n✅ Success! Data for {len(final_data)} subjects written to '{OUTPUT_FILE}'.")
            print("You can now deploy your '1st_year' folder to Netlify.")
        except Exception as e:
            print(f"\n❌ Error writing to JSON file: {e}")