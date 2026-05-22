import socket
import threading
import webview
import uvicorn
from src.gld_next.server import app

def get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def run_server(port: int):
    # Run uvicorn server in a separate thread
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")

def main():
    port = get_free_port()
    
    # Start server thread
    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    
    # Create window
    url = f"http://127.0.0.1:{port}"
    window = webview.create_window("Glide Desktop", url, width=1024, height=768)
    
    # Blocking call to start GUI loop. Server thread closes when GUI exits due to daemon=True
    webview.start()

if __name__ == "__main__":
    main()
