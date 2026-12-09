import os

def delete_file(path):
    if os.path.exists(path):
        os.remove(path)
        return f"Deleted file: {path}"
    return f"File not found: {path}"
