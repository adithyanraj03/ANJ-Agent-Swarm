async def read_file(path: str) -> str:
    """Read the contents of a file."""
    return f"Contents of {path}"

async def write_file(path: str, content: str) -> bool:
    """Write contents to a file."""
    return True
