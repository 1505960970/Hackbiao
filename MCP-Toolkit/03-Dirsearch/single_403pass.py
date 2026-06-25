import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

from pass403 import PathRepository, Query


def main():
    parser = argparse.ArgumentParser(description='Single path 403 bypass tool')
    parser.add_argument('-u', '--url', required=True, help='Target URL')
    parser.add_argument('-p', '--path', required=True, help='Path to bypass')
    args = parser.parse_args()

    url = args.url
    path = args.path

    if not url.startswith('http'):
        url = 'http://' + url

    if not path.startswith('/'):
        path = '/' + path

    dir_obj = PathRepository(path)
    query = Query(url, path, dir_obj)

    query.manipulateRequest()


if __name__ == '__main__':
    main()
