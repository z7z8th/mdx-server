# -*- coding: utf-8 -*-
# version: python 3.5

import threading
import re
import os
import sys


if sys.version_info < (3, 0, 0):
    import Tkinter as tk
    import tkFileDialog as filedialog
else:
    import tkinter as tk
    import tkinter.filedialog as filedialog

import traceback
from wsgiref.simple_server import make_server
from file_util import *
from mdx_util import *
from mdict_query import IndexBuilder


"""
browser URL:
http://localhost:8001/test
"""

content_type_map = {
    'html': 'text/html; charset=utf-8',
    'js': 'application/x-javascript',
    'ico': 'image/x-icon',
    'css': 'text/css',
    'jpg': 'image/jpeg',
    'png': 'image/png',
    'gif': 'image/gif',
    'mp3': 'audio/mpeg',
    'mp4': 'audio/mp4',
    'wav': 'audio/wav',
    'spx': 'audio/ogg',
    'ogg': 'audio/ogg',
    'eot': 'font/opentype',
    'svg': 'text/xml',
    'ttf': 'application/x-font-ttf',
    'woff': 'application/x-font-woff',
    'woff2': 'application/font-woff2',
}

try:
    # PyInstaller creates a temp folder and stores path in _MEIPASS
    #base_path = sys._MEIPASS
    base_path = os.path.abspath(os.path.dirname(sys.argv[0]))
except Exception:
    base_path = os.path.abspath(".")
        
res_dir = os.path.join(base_path, 'res')
print("[INFO] resouce path : " + res_dir)
builders = []
mdx_paths = []
url_map = {}

def get_url_map(mdx_path):
    result = {}
    files = []

    # resource_path = '/mdx'
    file_util_get_files(res_dir, files)
    mdx_dir = os.path.dirname(mdx_path)
    file_util_get_files(os.path.dirname(mdx_path), files, recursive=False)
    for f in files:
        if file_util_get_ext(f) in content_type_map:
            f = f.replace('\\', '/')
            if res_dir in f:
                # result[re.match(r'.*/res(/.*)', f).groups()[0]] = f
                bdir = res_dir
            elif mdx_dir in f:
                bdir = mdx_dir
            else:
                raise Exception(f'suspicious path `{f}`')

            relpath = os.path.relpath(f, bdir)
            result[f"/{relpath}"] = f

    return result

from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse


class MDXHttpHandler(SimpleHTTPRequestHandler):

    def _send_response(self, status, headers, body, is_head=False):
        self.send_response(status)
        for hdr in headers:
            self.send_header(*hdr)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        if not is_head:
            self.wfile.write(body)

    def do_HEAD(self):
        try:
            self._do_GET(is_head=True)
        except Exception as e:
            traceback.print_exc()
            self._send_response(500, [('Content-Type', 'text/html; charset=utf-8')], b'<h1>500 Internal Server Error</h1>')

    def do_GET(self):
        try:
            self._do_GET(is_head=False)
        except Exception as e:
            traceback.print_exc()
            self._send_response(500, [('Content-Type', 'text/html; charset=utf-8')], b'<h1>500 Internal Server Error</h1>')


    def _do_GET(self, is_head):
        # Parse the URL path and query parameters
        parsed_url = urlparse(self.path)
        path_info = parsed_url.path
        # query_params = parse_qs(parsed_url.query)
        path_info = os.path.normpath(path_info)
        # print(f'path_info {path_info}')

        # m = re.match('/(.*)', path_info)
        # word = ''
        # if m:
        #     word = m[0]

        if path_info in url_map:
            url_file = url_map[path_info]
            content_type = content_type_map.get(file_util_get_ext(url_file), 'text/html; charset=utf-8')
            self._send_response(200, [('Content-Type', content_type)], not is_head and file_util_read_byte(url_file), is_head)
        elif file_util_get_ext(path_info) in content_type_map:
            content_type = content_type_map.get(file_util_get_ext(path_info), 'text/html; charset=utf-8')
            mdd_content = None
            for b in builders:
                mdd_content = get_definition_mdd(path_info, b)
                if mdd_content:
                    break
            self._send_response(200 if mdd_content else 404, [('Content-Type', content_type)], not is_head and mdd_content, is_head)
        else:
            wdef = ''
            for b in builders:
                wdef += get_definition_mdx(path_info[1:], b, res_dir=res_dir)
            self._send_response(200 if wdef else 404, [('Content-Type', 'text/html; charset=utf-8')], wdef.encode('utf-8') or b'<h1>404 Not Found</h1>', is_head)


# 新线程执行的代码
def server_loop():
    HOST = '127.0.0.1'
    PORT = 8001

    server = HTTPServer((HOST, PORT), MDXHttpHandler)
    print(f'Server running at http://{HOST}:{PORT}/')

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
        server.server_close()


if __name__ == '__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", nargs="*", help="mdx file name")
    args = parser.parse_args()
    
    mdx_paths = args.filename
    print(f"mdx_paths {mdx_paths}")
    config = {}

    try:
        with open(os.path.join(base_path, 'config.json'), 'r', encoding='utf-8') as f:
            config = json.load(f)
    except Exception as e:
        print(f'[ERROR] Load config.json Failed. {e}')
        # traceback.print_exc()
    
    if not mdx_paths and config:
        mdx_paths = config.get('mdx_paths', [])

    # use GUI to select file, default to extract
    if not mdx_paths:
        root = tk.Tk()
        root.withdraw()
        ret_path = filedialog.askopenfilename(parent=root)
        if ret_path:
            mdx_paths = [ret_path]

    print(f"mdx_paths {mdx_paths}")
    for f in mdx_paths:
        if not os.path.exists(f):
            print(f"[WARN] MDX/MDD file {f} does not exist.")
            break
        else:
            url_map.update(get_url_map(f))

    print(f'[INFO] url_map {url_map}')

    if config.get('mdx_paths', []) != mdx_paths:
        config['mdx_paths'] = mdx_paths
        print(f"config {config}")
        try:
            with open(os.path.join(base_path, 'config.json'), 'w+', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except:
            print(f'[ERROR] Save config.json Failed.')
            traceback.print_exc()

    if mdx_paths:
        builders = [IndexBuilder(f) for f in mdx_paths]
        server_loop()
    else:
        print("[ERROR] Exiting, no mdx paths.")

