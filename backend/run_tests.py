import sys
import os
import pytest

backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    exit_code = pytest.main([os.path.join(backend_dir, "tests"), "-v", "-p", "no:asyncio", "-p", "no:langsmith"])
    sys.exit(exit_code)
