import os
import zipfile

def create_deployment_zip():
    # Define the files/folders to exclude
    exclude_dirs = {'.venv', 'venv', '__pycache__', '.git', 'chroma_db'} 
    exclude_files = {'.env', 'make_zip.py'}
    
    # Output zip file name
    zip_filename = 'museum_backend_deploy.zip'
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk('.'):
            # Modify dirs in-place to exclude specified directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                if file in exclude_files:
                    continue
                file_path = os.path.join(root, file)
                # Save the relative path in the zip
                arcname = os.path.relpath(file_path, '.')
                zipf.write(file_path, arcname)
                
    print(f"Zip file created successfully: {zip_filename}")

if __name__ == "__main__":
    create_deployment_zip()