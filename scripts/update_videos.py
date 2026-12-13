"""Refresh the "Latest on YouTube" thumbnails in the README from the Kinvecta channel feed."""
import html
import os
import re
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=UCq6KKSEOHweeYkd2HSSsSsw"
README = os.environ.get("README_PATH", "README.md")
MAX_VIDEOS = 3
START, END = "<!-- YOUTUBE:START -->", "<!-- YOUTUBE:END -->"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def main():
    req = urllib.request.Request(FEED, headers={"User-Agent": "profile-refresh"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for entry in root.findall("a:entry", NS)[:MAX_VIDEOS]:
        vid = entry.findtext("yt:videoId", namespaces=NS)
        title = html.escape(entry.findtext("a:title", namespaces=NS) or "", quote=True)
        link = entry.find("a:link", NS).get("href")
        items.append(f'<a href="{link}"><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" width="32%" alt="{title}" title="{title}"></a>')
    if not items:
        return
    readme = open(README, encoding="utf-8").read()
    block = START + " ".join(items) + END
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, readme, flags=re.S)
    if new != readme:
        open(README, "w", encoding="utf-8").write(new)
        print("README updated")
    else:
        print("No change")


if __name__ == "__main__":
    main()
