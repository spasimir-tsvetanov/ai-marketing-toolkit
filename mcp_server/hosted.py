"""Public read-only deployment. Only the reviewed snapshot is available."""
import os
from starlette.responses import JSONResponse, FileResponse
from starlette.routing import Route
from mcp.server.transport_security import TransportSecuritySettings
from mcp_server.server import mcp
from mcp_server import catalog
import uvicorn

host = os.environ.get("RENDER_EXTERNAL_HOSTNAME") or os.environ.get("PUBLIC_HOST")
if not host:
    raise RuntimeError("Set PUBLIC_HOST to the public hostname")
mcp.settings.stateless_http = True
mcp.settings.json_response = True
mcp.settings.transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,allowed_hosts=[host,host+":443"],
    allowed_origins=["https://"+host,"https://chatgpt.com","https://claude.ai","https://gemini.google.com"])
catalog.validate_registry()
app = mcp.streamable_http_app()
async def health(request):
    return JSONResponse({"status":"ok","mcp":"/mcp"})
async def download(request):
    path=request.path_params["path"]
    for package in catalog._catalog():
        for item in package["artifacts"]:
            if item["path"] == path:
                p=catalog._resolve(path)
                return FileResponse(p,filename=p.name,headers={"X-Content-Type-Options":"nosniff"})
    return JSONResponse({"error":"Unknown artifact"},status_code=404)
os.environ["DOWNLOAD_BASE_URL"]="https://"+host+"/files"
app.routes.extend([Route("/health",health),Route("/files/{path:path}",download)])
if __name__=="__main__":
    uvicorn.run(app,host="0.0.0.0",port=int(os.environ.get("PORT","8000")))
