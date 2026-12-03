import sys
from pathlib import Path

# the generator modules live in src/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
