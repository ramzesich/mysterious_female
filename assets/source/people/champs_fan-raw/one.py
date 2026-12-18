"""One picture from PixelLab: python one.py <job> <file>"""
import sys, urllib.request
from pathlib import Path
r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{sys.argv[1]}/download", headers={"User-Agent": "Mozilla/5.0"})
(Path(__file__).resolve().parent / sys.argv[2]).write_bytes(urllib.request.urlopen(r).read())
