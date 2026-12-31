"""Sign in and list the library's files:  python check_sharepoint.py  (changes nothing)"""
import sys

from services.sharepoint_service import SUPPORTED, SharePoint, SharePointError

try:
    sharepoint = SharePoint()
    drive_id = sharepoint.drive_id()
    print(f"Connected to library '{sharepoint.library}'\n")
    supported = skipped = 0
    for file in sharepoint.list_files(drive_id):
        if file["name"].lower().endswith(SUPPORTED):
            supported += 1
            print(f"  {file['path']}")
        else:
            skipped += 1
            print(f"  {file['path']}  (skipped: not PDF or Word)")
    print(f"\n{supported} file(s) to ingest, {skipped} skipped")
except SharePointError as error:
    sys.exit(str(error))
