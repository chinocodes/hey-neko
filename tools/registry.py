# tools/registry.py
from tools.read_file import read_file
from tools.delete_file import delete_file

TOOL_REGISTRY = {
    "read_file": read_file,
    "delete_file": delete_file,
}