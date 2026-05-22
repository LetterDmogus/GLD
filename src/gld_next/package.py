import shutil
import zipfile
from pathlib import Path

def pack_project(source_dir: Path | str, target_gld_file: Path | str) -> Path:
    """Compresses a project directory into a .gld file (ZIP)."""
    source_dir = Path(source_dir)
    target_gld_file = Path(target_gld_file)
    
    # Ensure parent dir exists
    target_gld_file.parent.mkdir(parents=True, exist_ok=True)
    
    # shutil.make_archive adds .zip extension automatically if format is zip,
    # so we create a temp zip then rename to .gld
    temp_zip = target_gld_file.with_suffix(".zip")
    shutil.make_archive(str(target_gld_file.with_suffix("")), 'zip', source_dir)
    
    if temp_zip.exists():
        temp_zip.rename(target_gld_file)
        
    return target_gld_file

def unpack_project(source_gld_file: Path | str, extract_dir: Path | str) -> Path:
    """Extracts a .gld file into a target directory safely."""
    source_gld_file = Path(source_gld_file)
    extract_dir = Path(extract_dir).resolve()
    
    extract_dir.mkdir(parents=True, exist_ok=True)
    
    with zipfile.ZipFile(source_gld_file, 'r') as zip_ref:
        for member in zip_ref.namelist():
            # Join the extract_dir with the member name
            # then resolve to get the absolute path
            target_path = (extract_dir / member).resolve()
            
            # Check if the resolved path is still within extract_dir
            if not str(target_path).startswith(str(extract_dir)):
                raise Exception(f"Attempted ZipSlip detected: {member}")
        
        zip_ref.extractall(extract_dir)
        
    return extract_dir
