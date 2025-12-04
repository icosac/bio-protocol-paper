#!/usr/bin/env python3

# Copyright (C) 2025 Paolo Vincenzo Fioretti, Michela Roccuzzo, Enrico Saccon, 
# Maria Pennuto, Manuela Basso
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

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
