from pathlib import Path
import argparse, sys
if __package__ in (None, ""):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mcp.server.fastmcp import FastMCP
from mcp_server import catalog

mcp=FastMCP("AI Marketing Toolkit",host="127.0.0.1",port=8000)

@mcp.tool()
def list_packages() -> list[dict]:
    """List the instructor-approved catalog entries and versions."""
    return catalog.list_packages()

@mcp.tool()
def get_package(package_id: str) -> dict:
    """Get metadata and available document IDs for a known package."""
    return catalog.get_package(package_id)

@mcp.tool()
def read_document(package_id: str, document_id: str) -> str:
    """Read an allowlisted instruction, reference or classroom prompt document."""
    return catalog.read_document(package_id,document_id)

@mcp.tool()
def list_artifacts(package_id: str) -> list[dict]:
    """List downloadable package assets and their checksums."""
    return catalog.list_artifacts(package_id)

@mcp.tool()
def get_artifact(package_id: str, artifact_id: str) -> dict:
    """Get artifact metadata and a configured HTTPS link, if available."""
    return catalog.get_artifact(package_id,artifact_id)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--transport",choices=("stdio","streamable-http"),default="stdio")
    args=parser.parse_args()
    catalog.validate_registry()
    mcp.run(transport=args.transport)
