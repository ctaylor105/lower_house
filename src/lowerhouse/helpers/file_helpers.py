from __future__ import annotations

import csv
import inspect
import os
from pathlib import Path


def find(path: str | Path, prefix='', contains=None, suffix='', ext=None, exact=False, recursive=False, is_dir=False):
    # Todo: expand to search for short paths and segments of paths
    if isinstance(path, str):
        path = Path(path)
    if ext is not None and not ext[0] == '.':
        ext = '.' + ext
    if ext is None:
        ext = ''
    r = ''
    if recursive:
        r = '**/'
    wildcard = '*'
    if exact:
        wildcard = ''
    if contains is None:
        _find = f'{r}{prefix}{wildcard}{suffix}{ext}'
    else:
        _find = f'{r}{prefix}{wildcard}{contains}{wildcard}{suffix}{ext}'
    if is_dir:
        _find = f'{_find}/'
    return sorted(path.glob(_find))


def get_cls_file_path(obj):
    if isinstance(obj, str):
        return Path(obj)
    if isinstance(obj, type):
        return Path(inspect.getfile(obj))
    else:
        return Path(inspect.getfile(obj.__class__))


def get_cls_parent_path(obj):
    path = get_cls_file_path(obj)
    return path.parent


def match_parent_dir(obj, directory: str):
    path = get_cls_file_path(obj)
    for parent in path.parents:
        if parent.name == directory:
            return parent


def get_file_path(start_path: str, short_path: str, steps: int = 0):
    """
    Gets the absolute file path for the short_path n steps back from the parent_path

    :param start_path: Starting location
    :param short_path: Path to child folder starting n steps back from start_path
    :param steps: number of steps back from start_path
    :return:
    """
    # Todo: incorporate search functionality
    parent_path = start_path
    for step in range(steps):
        parent_path = os.path.dirname(parent_path)
    return parent_path + short_path


def write_to_file(text: str, file_name: str, parent_path: str, short_path: str, ext: str, steps: int = 0):
    """
    Writes text to a file using get_file_path to define the location of the file
    :param text: Text to be written to file
    :param file_name: Name of file to write text to
    :param parent_path: See get_file_path
    :param short_path: See get_file_path
    :param ext: File extension
    :param steps: See get_file_path
    :return:
    """
    file_path = get_file_path(parent_path, short_path + file_name + ext, steps)
    with open(file_path, 'w') as file:
        file.write(text)


def get_csv_data(file_path: str | Path):
    """
    Creates array of csv data.

    :param file_path: file path
    :return: array of csv data
    """
    data = []
    with open(file_path, newline='') as file:
        _data = csv.reader(file)
        for row in _data:
            data.append(row)
    return data
