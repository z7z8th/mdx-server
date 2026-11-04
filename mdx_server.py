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
print("resouce path : " + res_dir)
builder = None
mdx_path = None
url_map = {}

def get_url_map():
    global mdx_path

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

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse


class MDXHttpHandler(BaseHTTPRequestHandler):

  def _send_response(self, status, headers, body):
      self.send_response(status)
      for hdr in headers:
        self.send_header(*hdr)
      self.end_headers()
      self.wfile.write(body)

  def do_GET(self):
    try:
        self._do_GET()
    except Exception as e:
        traceback.print_exc()
        self._send_response(500, [('Content-Type', 'text/html; charset=utf-8')], b'<h1>500 Internal Server Error</h1>')


  def _do_GET(self):
    # Parse the URL path and query parameters
    parsed_url = urlparse(self.path)
    path_info = parsed_url.path
    # query_params = parse_qs(parsed_url.query)
    path_info = os.path.normpath(path_info)
    # print(path_info)
    m = re.match('/(.*)', path_info)
    word = ''
    if m:
        word = m[0]

    if path_info in url_map:
        url_file = url_map[path_info]
        content_type = content_type_map.get(file_util_get_ext(url_file), 'text/html; charset=utf-8')
        self._send_response(200, [('Content-Type', content_type)], file_util_read_byte(url_file))
    elif file_util_get_ext(path_info) in content_type_map:
        content_type = content_type_map.get(file_util_get_ext(path_info), 'text/html; charset=utf-8')
        self._send_response(200, [('Content-Type', content_type)], get_definition_mdd(path_info, builder))
    else:
        wdef =  get_definition_mdx(path_info[1:], builder, res_dir=res_dir)
        if wdef:
            self._send_response(200, [('Content-Type', 'text/html; charset=utf-8')], wdef)
        else:
            self._send_response(404, [('Content-Type', 'text/html; charset=utf-8')], b'<h1>404 Not Found</h1>')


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
    parser.add_argument("filename", nargs='?', help="mdx file name")
    args = parser.parse_args()
    
    mdx_path = args.filename
    config = {}

    try:
        with open(os.path.join(base_path, 'config.json'), 'r') as f:
            config = json.load(f)
    except:
        print(f'*** Load config.json Failed.')
        traceback.print_exc()
    
    if not mdx_path and config:
        mdx_path = config['mdx_path']

    # use GUI to select file, default to extract
    if not mdx_path:
        root = tk.Tk()
        root.withdraw()
        mdx_path = filedialog.askopenfilename(parent=root)

    if not os.path.exists(mdx_path):
        print("Please specify a valid MDX/MDD file")
    else:
        if config['mdx_path'] != mdx_path:
            config['mdx_path'] = mdx_path
            try:
                with open(os.path.join(base_path, 'config.json'), 'w+') as f:
                    json.dump(config, f)
            except:
                print(f'*** Save config.json Failed.')
                traceback.print_exc()

        url_map = get_url_map()
        print(f'url_map {url_map}')

        builder = IndexBuilder(mdx_path)
        server_loop()

