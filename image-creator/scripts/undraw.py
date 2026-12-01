#!/usr/bin/env python3
"""unDraw illustration search / download.

  undraw.py search <keyword>      # list title and URL of matches (English keywords)
  undraw.py get <url> <out.svg>   # save the illustration as is

The illustration is saved in unDraw's own accent color (#6c63ff).
render.py swaps that color for the theme color (--main in theme.css) when it renders,
so changing theme.css and rendering again is enough to change the illustration color.
"""
import json
import subprocess
import sys
import urllib.parse


def fetch(url):
    # curl uses the system certificate store (python.org builds may lack one)
    return subprocess.run(["curl", "-sfL", "--max-time", "30", url],
                          capture_output=True, text=True, check=True).stdout


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) >= 2 and args[0] == "search":
        data = json.loads(fetch("https://undraw.co/api/search?q=" + urllib.parse.quote(" ".join(args[1:]))))
        for item in data.get("results", []):
            print(f"{item['title']}\t{item['media']}")
    elif len(args) == 3 and args[0] == "get":
        with open(args[2], "w", encoding="utf-8") as f:
            f.write(fetch(args[1]))
        print(args[2])
    else:
        sys.exit(__doc__)
