import zipfile
import io
import os
from pathlib import Path
from src.gld_next.package import unpack_project

def test_zipslip():
    # Create malicious zip in memory
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        # Try to write a file outside the extraction directory
        zf.writestr('../pwned.txt', 'pwned')
    
    buf.seek(0)
    
    extract_dir = Path('./test_extract')
    extract_dir.mkdir(exist_ok=True)
    
    zip_path = Path('malicious.gld')
    zip_path.write_bytes(buf.getvalue())
    
    print(f"Extracting {zip_path} to {extract_dir}...")
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            print(f"Zip members: {z.namelist()}")
        unpack_project(zip_path, extract_dir)
        print("ZipSlip FAILED TO DETECT!")
    except Exception as e:
        print(f"SUCCESS: Caught ZipSlip: {e}")
    finally:
        if zip_path.exists(): zip_path.unlink()
        if extract_dir.exists():
            import shutil
            shutil.rmtree(extract_dir)

if __name__ == "__main__":
    test_zipslip()
