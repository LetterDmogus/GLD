import socket
import threading
import webview
import uvicorn
import argparse
import webbrowser
import sys
from pathlib import Path
from src.gld_next.server import app, set_project_dir

class API:
    def __init__(self, window):
        self.window = window

    def save_as_dialog(self, title="Save File", file_types=('PDF files (*.pdf)', 'All files (*.*)'), save_filename='output.pdf'):
        print(f"Glide GUI Bridge: Opening Save As dialog | Title: {title} | Filename: {save_filename}")
        result = self.window.create_file_dialog(
            webview.FileDialog.SAVE, 
            directory=str(Path.home()), 
            save_filename=save_filename,
            file_types=file_types
        )
        print(f"Glide GUI Bridge: Dialog result: {result}")
        
        # result can be a tuple (filename,) or None
        if result:
            if isinstance(result, (list, tuple)):
                path = result[0]
            else:
                path = result
            
            # Linux GTK dialogs sometimes return file:// URIs
            if isinstance(path, str) and path.startswith("file://"):
                from urllib.parse import unquote
                path = unquote(path[7:])
                
            print(f"Glide GUI: Selected path: {path}")
            return path
        return None

def get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def run_server(port: int, host: str = "127.0.0.1"):
    # Initialize with current directory as default project dir
    set_project_dir(Path("."))
    # Run uvicorn server
    print(f"Glide Server: Running at http://{host}:{port}")
    print("Press Ctrl+C to stop the server")
    try:
        uvicorn.run(app, host=host, port=port, log_level="error", access_log=False)
    except KeyboardInterrupt:
        print("\nGlide Server: Stopping...")
        sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="Glide IDE Desktop & Server")
    parser.add_argument("--server", action="store_true", help="Run in server mode only")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser automatically in server mode")
    parser.add_argument("--port", type=int, default=0, help="Port to run on (default: 8000 for server, random for GUI)")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind to (default: 127.0.0.1)")
    args = parser.parse_args()

    if args.server:
        port = args.port or 8000
        if not args.no_browser:
            webbrowser.open(f"http://{args.host}:{port}")
        # Run server in main thread
        run_server(port, args.host)
        return

    # GUI Mode
    port = args.port or get_free_port()
    
    # Start server thread
    server_thread = threading.Thread(target=run_server, args=(port, "127.0.0.1"), daemon=True)
    server_thread.start()
    
    # Create window
    url = f"http://127.0.0.1:{port}"
    window = webview.create_window(
        "Glide IDE", 
        url, 
        width=1200, 
        height=800,
        min_size=(800, 600),
        resizable=True,
        text_select=True,
        background_color='#191a21'
    )
    
    api = API(window)
    window.expose(api.save_as_dialog)
    webview.start()

if __name__ == "__main__":
    main()
