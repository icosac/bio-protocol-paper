#!/usr/bin/env python3

"""Rename and regroup TIF files by time (T), well (W), and site (S).

The script searches recursively for .tif/.TIF files and moves them into
an output structure grouped by well and site:

output/
└─ <Well>_S<Site>/
     T<Time>_<Well>_S<Site>.TIF
"""

import os
import re
import shutil
from pathlib import Path

files = []

fileRe = r"-[tT](?P<T>\d+).*_(?P<W>[A-Za-z]\d+)_[sS](?P<S>\d+)"


def findFiles(path="."):
    """
    Recursively collect .tif/.TIF files, skipping folders that contain "Test".

    :param path: Root folder to start the search (default: current directory).
    """
    for file in os.listdir(os.path.join(os.getcwd(), path)):
        if file.endswith(".TIF") or file.endswith(".tif"):
            files.append(os.path.join(path, file))
        elif os.path.isdir(os.path.join(path, file)) and "Test" not in file:
            findFiles(os.path.join(path, file))


def copyFiles(outputPath="output"):
    """
    Move files into the output folder using the normalized name format.

    Filenames are parsed with `fileRe` to extract T (time), W (well), and
    S (site). Files are moved into `<outputPath>/<W>_S<S>/T<T>_<W>_S<S>.TIF`.

    :param outputPath: Destination root directory (default: "output").
    """
    counter = 0
    for file in files:
        print("{:.2f}%".format(counter / len(files) * 100.0), end="\r")
        m = re.search(fileRe, Path(file).stem)
        if m:
            T = m.groupdict()["T"]
            W = m.groupdict()["W"]
            S = m.groupdict()["S"]

            dirName = os.path.join(outputPath, f"{W}_S{S}")

            if not os.path.isdir(dirName):
                os.makedirs(dirName, exist_ok=True)

            shutil.move(file, os.path.join(dirName, f"T{T}_{W}_S{S}.TIF"))
        counter += 1


def main():
    findFiles()
    copyFiles()


if __name__ == "__main__":
    main()
