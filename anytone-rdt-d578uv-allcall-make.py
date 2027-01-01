# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Makes the open samples of anytone-rdt-d578uv-allcall.py with anytone-rdt-d578uv-asked4-make.py, in the same way and with the same words on the command line: jobs, make, compare."""
import importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); R.A = importlib.import_module('anytone-rdt-d578uv-allcall'); R.NAME = 'allcall'
if __name__ == '__main__': R.main()
