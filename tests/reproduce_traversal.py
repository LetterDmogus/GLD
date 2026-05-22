import asyncio
from pathlib import Path
from src.gld_next.server import open_project, export_project, app
from fastapi import HTTPException

async def test_traversal():
    print("Testing Path Traversal in open_project...")
    try:
        # Try to open a file outside projects/
        await open_project("../../../../../../../etc/passwd")
        print("VULNERABILITY CONFIRMED: open_project allowed traversal!")
    except HTTPException as e:
        print(f"open_project result: {e.status_code}: {e.detail}")
    except Exception as e:
        print(f"open_project threw: {type(e).__name__}: {e}")

    print("\nTesting Path Traversal in export_project...")
    try:
        await export_project("../../../../../../../etc/passwd")
        print("VULNERABILITY CONFIRMED: export_project allowed traversal!")
    except HTTPException as e:
        print(f"export_project result: {e.status_code}: {e.detail}")
    except Exception as e:
        print(f"export_project threw: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test_traversal())
