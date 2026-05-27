import sys
import json
import asyncio
from pathlib import Path
from typing import Optional, List, Dict, Any
from .core import Project
from .renderer import PDFRenderer
from . import utils_server

class GLBoostServer:
    def __init__(self, project_dir: Path):
        self.project_dir = project_dir.resolve()
        self.project = Project(self.project_dir)
        utils_server.set_project_dir(self.project_dir)

    async def run(self):
        """Run the MCP server over stdio."""
        # Use stderr for logs so they don't interfere with stdout JSON-RPC
        print(f"GL-BOOST MCP Server starting for: {self.project_dir}", file=sys.stderr)
        
        while True:
            # Read from stdin
            line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not line:
                break
            
            try:
                request = json.loads(line)
                response = await self.handle_request(request)
                if response:
                    print(json.dumps(response), flush=True)
            except json.JSONDecodeError:
                continue
            except Exception as e:
                print(f"Error handling request: {e}", file=sys.stderr)

    async def handle_request(self, request: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        req_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})

        # MCP Lifecycle Methods
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "capabilities": {
                        "tools": { "list": True },
                        "resources": { "list": True, "subscribe": False }
                    },
                    "serverInfo": {
                        "name": "gl-boost",
                        "version": "1.0.0"
                    }
                }
            }

        # Resource Listing (Self-Identification)
        if method == "resources/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "resources": [
                        {
                            "uri": "glide://docs/skill-guide",
                            "name": "GLIDE Writing & Structure Guide",
                            "description": "Essential guide for AI to understand GLIDE's frontmatter, directives (figure, table, fields), and formal standards.",
                            "mimeType": "text/markdown"
                        },
                        {
                            "uri": "glide://project/config",
                            "name": "Current Project Configuration",
                            "description": "The global settings for the current document (margins, styles, metadata).",
                            "mimeType": "application/x-yaml"
                        }
                    ]
                }
            }

        # Resource Reading
        if method == "resources/read":
            uri = params.get("uri")
            if uri == "glide://docs/skill-guide":
                guide_path = Path("docs/agent_bootstrap/GLIDE_AI.md")
                content = guide_path.read_text(encoding="utf-8") if guide_path.exists() else "Guide not found."
                return {"jsonrpc": "2.0", "id": req_id, "result": {"contents": [{"uri": uri, "text": content}]}}

            if uri == "glide://project/config":
                cfg_path = self.project_dir / "config.yaml"
                content = cfg_path.read_text(encoding="utf-8") if cfg_path.exists() else "Config not found."
                return {"jsonrpc": "2.0", "id": req_id, "result": {"contents": [{"uri": uri, "text": content}]}}

        # Tool Listing

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": [
                        {
                            "name": "glide_project_scout",
                            "description": "Lists the project structure: all chapters (.md), inserted PDFs, and asset folders. Useful for orientation.",
                            "inputSchema": { "type": "object", "properties": {} }
                        },
                        {
                            "name": "glide_health_monitor",
                            "description": "Runs validation to find issues like missing images, broken citations, or structural warnings (multiple H1s).",
                            "inputSchema": { "type": "object", "properties": {} }
                        },
                        {
                            "name": "glide_pdf_builder",
                            "description": "Triggers the professional 2-pass PDF rendering process with page number stamping.",
                            "inputSchema": { 
                                "type": "object", 
                                "properties": {
                                    "output_path": { "type": "string", "description": "Optional absolute path for the output PDF. Defaults to project folder." }
                                } 
                            }
                        }
                    ]
                }
            }

        # Tool Execution
        if method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            
            try:
                if tool_name == "glide_project_scout":
                    return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": self.tool_project_scout()}]}}
                
                elif tool_name == "glide_health_monitor":
                    return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": self.tool_health_monitor()}]}}
                
                elif tool_name == "glide_pdf_builder":
                    output_path = tool_args.get("output_path")
                    result_text = await self.tool_pdf_builder(output_path)
                    return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": result_text}]}}
                
                else:
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Tool not found: {tool_name}"}}
            except Exception as e:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(e)}}

        # Return null for notifications (methods without ID)
        if req_id is None:
            return None

        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}

    # --- Tool Implementations ---

    def tool_project_scout(self) -> str:
        sections = self.project.get_sections()
        structure = {
            "project_root": str(self.project_dir),
            "config": {
                "title": self.project.config.title,
                "author": self.project.config.author,
                "theme": self.project.config.theme,
                "citation_style": self.project.config.citation_style
            },
            "chapters": [str(s.path.relative_to(self.project_dir)) for s in sections],
            "assets_folder": "images/",
            "total_sections": len(sections)
        }
        return json.dumps(structure, indent=2)

    def tool_health_monitor(self) -> str:
        errors = self.project.validate()
        status = "Healthy" if not errors else f"{len(errors)} issues found"
        return json.dumps({"status": status, "health_issues": errors}, indent=2)

    async def tool_pdf_builder(self, output_path: Optional[str]) -> str:
        renderer = PDFRenderer()
        target = Path(output_path) if output_path else self.project_dir / "output.pdf"
        
        # Security: Ensure target is not outside project unless absolute path provided
        if not target.is_absolute():
            target = (self.project_dir / target).resolve()

        target.parent.mkdir(parents=True, exist_ok=True)
        
        # Force a fresh project load for build
        self.project = Project(self.project_dir)
        renderer.render_project(self.project_dir, target)
        return f"Build Successful. Final PDF generated at: {target.absolute()}"

def start_boost(project_dir: Path):
    server = GLBoostServer(project_dir)
    asyncio.run(server.run())
