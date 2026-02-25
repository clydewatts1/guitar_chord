import sys
import os

# Add the project root directory to the python path so 'src' can be imported by tests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
