import os
import subprocess
from concurrent.futures import ThreadPoolExecutor  # For multithreading
from tqdm import tqdm

# Get the directory of the Python script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Ask for the world name
world_name = input("Enter the name of the Minecraft world: ")

# Paths relative to the script's directory
base_folder = os.path.join(script_dir, world_name)
exe_path = os.path.join(script_dir, "anvilregion-repacker.exe")
archive_path = os.path.join(script_dir, f"{world_name}.zip")

# Path to the 7-Zip executable (ensure this is correct for your system)
seven_zip_path = r"C:\Program Files\7-Zip\7z.exe"

# Check if the base folder exists, otherwise extract the .zip archive into a folder named world_name
if not os.path.exists(base_folder):
    if os.path.exists(archive_path):
        print(f"Extracting {archive_path} into {base_folder} using 7-Zip...")
        os.makedirs(base_folder, exist_ok=True)  # Create the folder if it doesn't already exist
        extraction_result = subprocess.run(
            [seven_zip_path, "x", archive_path, f"-o{base_folder}"], check=True
        )
        if extraction_result.returncode != 0:
            print(f"Error: Failed to extract {archive_path} into {base_folder} using 7-Zip!")
            exit(1)
    else:
        print(f"Error: Neither folder '{base_folder}' nor file '{archive_path}' exists!")
        exit(1)

# List of subfolders to process
subfolders = [
    rf"{world_name}_the_end\DIM1\region",
    rf"{world_name}\region",
    rf"{world_name}_nether\DIM-1\region"
]

def process_file(file_path):
    """Processes a single .mca file."""
    # Create the .bin file
    new_file = file_path + ".bin"
    subprocess.run([exe_path, "-c", "-i", file_path, "-o", new_file], check=True)
    os.remove(file_path)  # Delete the original .mca file

    # Create a .7z archive for the .bin file using 7-Zip (silent mode)
    archive_path = new_file + ".7z"
    subprocess.run([seven_zip_path, "a", archive_path, new_file, "-bsp0", "-bso0"], check=True)
    os.remove(new_file)  # Delete the .bin file

# Loop through each subfolder
for subfolder in subfolders:
    folder_path = os.path.join(base_folder, subfolder)

    # Gather all .mca files to process
    mca_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith(".mca")]

    # Use ThreadPoolExecutor for multithreading
    with ThreadPoolExecutor() as executor:
        list(tqdm(executor.map(process_file, mca_files), total=len(mca_files), desc=f"Processing {subfolder}"))

# Use 7-Zip to compress the entire Minecraft world folder into a .7z file with maximum compression
compressed_world_path = os.path.join(script_dir, f"{world_name}.7z")
print(f"Compressing {base_folder} into {compressed_world_path} with maximum compression using 7-Zip...")
compression_result = subprocess.run(
    [seven_zip_path, "a", "-mx=9", compressed_world_path, base_folder], check=True
)
if compression_result.returncode == 0:
    print("Compression completed successfully!")
else:
    print("Error occurred during compression!")

print("All specified .mca files have been processed, and the Minecraft world folder has been compressed!")