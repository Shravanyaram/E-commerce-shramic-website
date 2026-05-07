import os

CLIENT_ID     = os.environ.get("AZURE_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("AZURE_CLIENT_SECRET", "")
TENANT_ID     = os.environ.get("AZURE_TENANT_ID", "")

AUTHORITY     = f"https://login.microsoftonline.com/common"
REDIRECT_PATH = "/auth/callback"

SCOPE = ["User.Read"]