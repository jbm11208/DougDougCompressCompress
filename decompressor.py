import os
import subprocess
from concurrent.futures import ThreadPoolExecutor  # For multithreading
from tqdm import tqdm
import shutil

# Get the directory of the Python script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Ask for the world name
world_name = input("Enter the name of the Minecraft world: ")

# Paths relative to the script's directory
base_folder = os.path.join(script_dir, world_name)
exe_path = os.path.join(script_dir, "anvilregion-repacker.exe")
archive_path = os.path.join(script_dir, f"{world_name}.7z")

# Path to the 7-Zip executable (ensure this is correct for your system)
seven_zip_path = r"C:\Program Files\7-Zip\7z.exe"

# Check if the .7z archive exists, otherwise process the folder directly
if not os.path.exists(base_folder):
    if os.path.exists(archive_path):
        print(f"Extracting {archive_path} using 7-Zip...")
        extraction_result = subprocess.run(
            [seven_zip_path, "x", archive_path, f"-o{script_dir}"], check=True
        )
        if extraction_result.returncode != 0:
            print(f"Error: Failed to extract {archive_path} using 7-Zip!")
            exit(1)
    else:
        print(f"Error: Neither folder '{base_folder}' nor file '{archive_path}' exists!")
        exit(1)

# List of subfolders to process, each assigned to its own thread and `.exe` copy
subfolders = {
    "end": f"{world_name}_the_end",
    "overworld": f"{world_name}",
    "nether": f"{world_name}_nether"
}

# Create three separate `.exe` copies for subfolder processing
exe_copies = {key: os.path.join(script_dir, f"anvilregion-repacker-{key}.exe") for key in subfolders.keys()}
for key, copy_path in exe_copies.items():
    shutil.copy(exe_path, copy_path)

def process_subfolder(subfolder_name, subfolder_path):
    """Processes all .7z files in a single subfolder using a dedicated `.exe` copy."""
    folder_path = os.path.join(base_folder, subfolder_path.replace("/", os.sep))  # Adjust path for OS compatibility

    # Gather all .7z files in the current subfolder
    z_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith(".7z")]
    thread_exe_path = exe_copies[subfolder_name]  # Assign the `.exe` copy for this thread

    # Process each archive in the subfolder
    for archive_path in tqdm(z_files, desc=f"Processing .7z archives in {subfolder_name}"):
        process_archive(archive_path, thread_exe_path)

def process_archive(archive_path, thread_exe_path):
    """Extracts a single .7z file, converts its .bin files, and cleans up."""
    folder_path = os.path.dirname(archive_path)

    extraction_result = subprocess.run(
        [seven_zip_path, "x", archive_path, f"-o{folder_path}", "-bsp0", "-bso0"], check=True
    )
    if extraction_result.returncode != 0:
        print(f"Error: Failed to extract {archive_path}")
        return

    # Find and process extracted .bin files
    bin_files = [
        os.path.join(folder_path, file)
        for file in os.listdir(folder_path)
        if file.endswith(".bin")
    ]

    for bin_file in bin_files:
        original_file_path = bin_file[:-4]  # Remove ".bin" to get the original file name
        conversion_result = subprocess.run([thread_exe_path, "-d", "-i", bin_file, "-o", original_file_path], check=True)

        if conversion_result.returncode == 0:
            os.remove(bin_file)  # Delete the .bin file
        else:
            print(f"Error converting {bin_file}!")

    # Delete the processed .7z archive
    os.remove(archive_path)

# Use ThreadPoolExecutor to process subfolders in parallel
print("Starting multithreaded processing for subfolders...")
with ThreadPoolExecutor() as executor:
    for subfolder_name, subfolder_path in subfolders.items():
        executor.submit(process_subfolder, subfolder_name, subfolder_path)

# Cleanup the three dedicated `.exe` copies
for exe_copy in exe_copies.values():
    if os.path.exists(exe_copy):
        os.remove(exe_copy)

# Verify and delete any leftover `.bin` files
print("Verifying and deleting any leftover .bin files...")
bin_files_to_delete = [
    os.path.join(root, file)
    for subfolder in subfolders.values()
    for subfolder_path in [os.path.join(base_folder, subfolder.replace("/", os.sep))]
    for root, _, files in os.walk(subfolder_path)
    for file in files
    if file.endswith(".bin")
]

for bin_file in tqdm(bin_files_to_delete, desc="Deleting leftover .bin files"):
    print(f"Deleting leftover .bin file: {bin_file}")
    os.remove(bin_file)

# Use 7-Zip to compress the entire subfolders (end, overworld, and nether) directly into the `.zip` file
compressed_world_path = os.path.join(script_dir, f"{world_name}.zip")
print(f"Compressing entire end, overworld, and nether subfolders into {compressed_world_path} using 7-Zip...")
compression_result = subprocess.run(
    [seven_zip_path, "a", compressed_world_path, os.path.join(base_folder, f"{world_name}_the_end"),
     os.path.join(base_folder, f"{world_name}"),
     os.path.join(base_folder, f"{world_name}_nether")],
    check=True
)
if compression_result.returncode == 0:
    print("Compression completed successfully!")
else:
    print("Error occurred during compression!")

print("All files have been restored, and the Minecraft world folder has been compressed into a .zip file!")