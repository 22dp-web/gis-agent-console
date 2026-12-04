# conftest.py —— 让 pytest 能找到 src/ 下的模块
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))