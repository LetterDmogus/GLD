import socket
import threading
import webview
import uvicorn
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

def run_server(port: int):
    # Initialize with current directory as default project dir
    set_project_dir(Path("."))
    # Run uvicorn server in a separate thread
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")

def main():
    port = get_free_port()
    
    # Start server thread
    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    
    # Create window
    # min_size and resizable help ensure OS decorations stay visible
    url = f"http://127.0.0.1:{port}"
    window = webview.create_window(
        "Glide Desktop", 
        url, 
        width=1200, 
        height=800,
        min_size=(800, 600),
        resizable=True,
        text_select=True,
        zoomable=False,
        confirm_close=True,
        background_color='#191a21'
    )
    
    # Initialize bridge
    api = API(window)
    window.expose(api.save_as_dialog)
    
    # Start GUI loop (debug disabled for production)
    webview.start(debug=False)

if __name__ == "__main__":
    main()
