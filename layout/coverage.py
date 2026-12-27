"""Step 5 checked apart from analyse.py: every bit that differs between two samples must be in layout.json, as a field, a mark or an unknown.
coverage.py [BUNDLE] - reads the sample files itself and takes only positions from layout.json."""
import csv, json, os, sys
import numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else '/bundle'
y = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layout.json')))
files = sorted(os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if f.endswith('.g77'))
first = np.fromfile(files[0], np.uint8)
diff = np.zeros(len(first), np.uint8)
for f in files:
    diff |= np.fromfile(f, np.uint8) ^ first
const = np.zeros(len(first), np.uint8)
for c in y['constant']:
    const[c['position']:c['position'] + c['size']] = 255
print('samples:', len(files), ' bytes that differ:', int((diff != 0).sum()))
print('differing bits inside runs called constant:', int(np.unpackbits(diff & const).sum()))
bits = np.zeros(len(first), np.uint8)
for c in y['constant_bits']:
    bits[c['position']] |= c['mask']
print('differing bits called constant in constant_bits:', int(np.unpackbits(diff & bits).sum()))
n = y['bytes']
print('counts of layout.json:', json.dumps(n))
total = sum(v for k, v in n.items() if k.startswith('constant')) + n['that_differ']
ok = total == len(first) and n['that_differ'] == int((diff != 0).sum()) == n['in_a_field_or_mark'] + n['partly_or_not_explained']
ok = ok and not (diff & const).any() and not (diff & bits).any()
print('all of them together: %d of %d bytes' % (total, len(first)))
print('step 5:', 'holds' if ok else 'DOES NOT HOLD')
sys.exit(not ok)
