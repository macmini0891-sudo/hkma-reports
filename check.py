import os
import platform
import socket

print(f"Hostname: {socket.gethostname()}")
print(f"OS: {platform.system()} {platform.release()}")
print(f"Current directory: {os.getcwd()}")
print(f"User: {os.getenv('USER') or os.getenv('USERNAME')}")
print(f"Python path: {os.sys.executable}")
