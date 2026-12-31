"""Read-only access to one SharePoint document library through Microsoft Graph."""
import os
import time
from collections.abc import Iterator
from urllib.parse import quote, unquote, urlparse

import httpx
import msal

import config  # noqa: F401  (loads .env)

GRAPH = "https://graph.microsoft.com/v1.0"
SUPPORTED = (".pdf", ".docx")


class SharePointError(Exception):
    pass


def _setting(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise SharePointError(f"{name} is not set")
    return value


class SharePoint:
    def __init__(self):
        self.site_url = _setting("SHAREPOINT_SITE_URL").rstrip("/")
        self.library = _setting("SHAREPOINT_LIBRARY")
        self._app = msal.ConfidentialClientApplication(
            _setting("AZURE_CLIENT_ID"),
            authority=f"https://login.microsoftonline.com/{_setting('AZURE_TENANT_ID')}",
            client_credential=_setting("AZURE_CLIENT_SECRET"),
        )
        self._http = httpx.Client(timeout=60)

    def _token(self) -> str:
        # msal caches the token and renews it when needed
        result = self._app.acquire_token_for_client(["https://graph.microsoft.com/.default"])
        if "access_token" not in result:
            raise SharePointError(f"Sign-in failed: {result.get('error_description', result.get('error'))}")
        return result["access_token"]

    def _request(self, url: str) -> httpx.Response:
        for _ in range(5):
            # downloads redirect to a pre-signed URL; httpx drops the token when the host changes
            response = self._http.get(
                url, headers={"Authorization": f"Bearer {self._token()}"}, follow_redirects=True
            )
            if response.status_code not in (429, 503):
                break
            time.sleep(int(response.headers.get("Retry-After", 5)))
        if response.is_error:
            hint = ""
            if response.status_code in (401, 403):
                hint = "\nCheck admin consent for Sites.Selected AND the app's read grant on this site."
            raise SharePointError(f"Graph returned {response.status_code} for {url}\n{response.text}{hint}")
        return response

    def get(self, url: str) -> dict:
        return self._request(url).json()

    def download(self, drive_id: str, item_id: str) -> bytes:
        return self._request(f"{GRAPH}/drives/{drive_id}/items/{item_id}/content").content

    def get_all(self, url: str) -> Iterator[dict]:
        while url:
            page = self.get(url)
            yield from page["value"]
            url = page.get("@odata.nextLink")

    def site_id(self) -> str:
        parts = urlparse(self.site_url)
        return self.get(f"{GRAPH}/sites/{parts.netloc}:{quote(unquote(parts.path))}")["id"]

    def drive_id(self) -> str:
        """The id of the configured library. Never falls back to another one."""
        drives = list(self.get_all(f"{GRAPH}/sites/{self.site_id()}/drives"))
        wanted = self.library.casefold()
        for drive in drives:
            url_name = unquote(drive.get("webUrl", "").rstrip("/").split("/")[-1])
            if wanted in (drive["name"].casefold(), url_name.casefold()):
                return drive["id"]
        names = ", ".join(d["name"] for d in drives) or "none"
        raise SharePointError(f"Library '{self.library}' not found. Libraries on this site: {names}")

    def list_files(self, drive_id: str, folder_id: str | None = None, prefix: str = "") -> Iterator[dict]:
        """Every file in the library, including subfolders, with its relative path."""
        folder = f"items/{folder_id}" if folder_id else "root"
        for item in self.get_all(f"{GRAPH}/drives/{drive_id}/{folder}/children"):
            path = prefix + item["name"]
            if "folder" in item:
                yield from self.list_files(drive_id, item["id"], path + "/")
            elif "file" in item:
                yield {**item, "path": path}
