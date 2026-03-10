# -*- coding: utf-8 -*-
"""GUI shortcut entry point."""
import subprocess
import sys
from pathlib import Path

# Add project root to path so 'src' can be imported
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Get the path to src/gui.py relative to project root
gui_script = project_root / "src" / "gui.py"

if __name__ == "__main__":
    # Run streamlit properly using subprocess
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(gui_script)])
