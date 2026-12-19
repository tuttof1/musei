# Rifà la pulizia (OIDN) delle mappe già cotte: grezzo_*.npy -> pulito_*.npy
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import denoise
for f in sorted(glob.glob(os.path.join(sys.argv[1], 'grezzo_*.npy'))):
    px = np.load(f); out = denoise(px); np.save(f.replace('grezzo_', 'pulito_'), out); print('pulito', os.path.basename(f), float(np.percentile(out, 92)), flush=True)
