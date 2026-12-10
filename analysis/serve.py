#!/usr/bin/env python3
"""Serve the research viewer locally, without third-party runtime dependencies."""
import argparse,http.server,functools
from pathlib import Path
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--port',type=int,default=8765);a=ap.parse_args()
    root=Path(__file__).resolve().parents[1]
    handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
    print(f'Open http://127.0.0.1:{a.port}/analysis/ ; press Ctrl-C to stop',flush=True)
    with http.server.ThreadingHTTPServer(('127.0.0.1',a.port),handler) as server:server.serve_forever()
