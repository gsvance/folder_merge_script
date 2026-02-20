#!/usr/bin/env python3
"""Carefully merge the contents of two or more directories into one."""


import argparse
import os
from os import path


INDENT = " " * 2


def test_file(my_file):
    if not os.path.isfile(my_file):
        raise IOError(f"no such file: {my_file!r}")


def test_dir(my_dir):
    if not os.path.isdir(my_dir):
        raise IOError(f"no such directory: {my_dir!r}")


def identical(file1, file2):
    test_file(file1)
    test_file(file2)
    with open(file1, "rb") as fileobj1:
        with open(file2, "rb") as fileobj2:
            byte1 = fileobj1.read(1)
            byte2 = fileobj2.read(1)
            while bool(byte1) and bool(byte2):
                if byte1 != byte2:
                    return False
                byte1 = fileobj1.read(1)
                byte2 = fileobj2.read(1)
            return bool(byte1) == bool(byte2)


def all_identical(files):
    for i in range(len(files) - 1):
        if not identical(files[i], files[i + 1]):
            return False
    return True


def files_and_dirs(dir_path):
    test_dir(dir_path)
    files, dirs = list(), list()
    for item in sorted(os.listdir(dir_path)):
        item_path = os.path.join(dir_path, item)
        if os.path.isfile(item_path):
            files.append(item)
        elif os.path.isdir(item_path):
            dirs.append(item)
        else:
            raise IOError(f"unknown item in file system: {item_path!r}")
    return files, dirs


def check_sources(sources, destination):
    unique_sources = set()
    for source in sources:
        test_dir(source)
        if source in unique_sources:
            raise ValueError("duplicate source directory: {source!r}")
        else:
            unique_sources.add(source)
    if os.path.isdir(destination) and destination not in unique_sources:
        sources.append(destination)


def print_confirmation(sources, destination, dry_run):
    print("Source directories:")
    for source in sources:
        print(INDENT, source, sep="")
    print("Destination directory:")
    print(INDENT, destination, sep="")
    if dry_run:
        print("This is a DRY RUN. The file system will NOT be altered.")
    else:
        print("This is REAL MERGE. File system changes WILL occur.")
    answer = input("Proceed? [y/n] ")
    if answer.lower() not in {"y", "yes"}:
        print("Aborting.")
        raise SystemExit


def create_roster(sources):
    
    roster = dict()
    for source in sources:
        files, dirs = files_and_dirs(source)
        
        for f in files:
            f_path = path.join(source, f)
            test_file(f_path)
            if f not in roster:
                roster[f] = list()
            roster[f].append(f_path)
        
        for d in dirs:
            d_path = path.join(source, d)
            test_dir(d_path)
            if d not in roster:
                roster[d] = list()
            roster[d].append(d_path)
            d_roster = create_roster([d_path])
            for item in d_roster.keys():
                f_or_d = path.join(d, item)
                f_or_d_path = path.join(source, f_or_d)
                if f_or_d not in roster:
                    roster[f_or_d] = list()
                roster[f_or_d].extend(d_roster[item])
    
    return roster


def make_judgements(roster):
    
    judgements = dict()
    for item in roster.keys():
        
        if isinstance(roster[item], list):
            if len(roster[item]) == 0:
                raise RuntimeError
            elif len(roster[item]) == 1:
                judgements[item] = "MOVE FILE"
            elif all_identical(roster[item]):
                judgements[item] = "DELETE REDUNDANT COPIES"
            else:
                judgements[item] = "FILE MERGE CONFLICT"
        
        elif isinstance(roster[item], dict):
            judgements[item] = "INCLUDE MERGED SUBDIRECTORY"
            judgements.update(make_judgements(roster[item]))
        
        else:
            raise RuntimeError
    
    return judgements


def print_judgements(judgements):
    for key, value in judgements.items():
        print(repr(key), value)


def merge(sources, destination, dry_run):
    check_sources(sources, destination)
    print_confirmation(sources, destination, dry_run)
    roster = create_roster(sources)
    print("{")
    for k, v in roster.items():
        print(" " * 4, repr(k), ":\n", " " * 8, repr(v), "\n", sep="", end="")
    print("}")
    #judgements = make_judgements(roster)
    #print_judgements(judgements)
    if not dry_run:
        # execute the merge
        print("Merging has finished.")
    else:
        print("Dry run completed.")


def main():
    parser = argparse.ArgumentParser(
        description="Merge contents of multiple directories into one."
    )
    parser.add_argument("sources", metavar="source_dir", nargs="+",
                        help="a source directory to merge from")
    parser.add_argument("destination", metavar="dest_dir",
                        help="the destination (merged) directory")
    parser.add_argument("-d", "--dry_run", dest="dry_run", action="store_true",
                        help="print a \"dry run\" without actually merging")
    args = parser.parse_args()
    merge(args.sources, args.destination, args.dry_run)


if __name__ == "__main__":
    main()

