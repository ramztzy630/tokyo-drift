"""HDRI Poly Haven (CC0) 1k -> langit 512x256 .hdr untuk pantulan: python hdri.py <masuk.hdr> <keluar.hdr> <kolom matahari 0..1|-> <rata terang> <maks>"""
import sys, numpy as np, cv2
a = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED).astype('f4'); W = 1024; a = cv2.resize(a, (W, 512), interpolation=cv2.INTER_AREA)
if sys.argv[3] != '-': a = np.roll(a, int(round((.9904 - float(sys.argv[3])) * W)), 1)              # matahari HDRI disejajarkan dengan arah matahari game (barat)
l = a.mean(2, keepdims=True); a *= float(sys.argv[4]) / np.average(np.minimum(l, np.percentile(l, 99.5))); m = float(sys.argv[5]); l = a.max(2, keepdims=True); a *= np.minimum(1, m / np.maximum(l, 1e-6))
cv2.imwrite(sys.argv[2], cv2.resize(a, (512, 256), interpolation=cv2.INTER_AREA))
