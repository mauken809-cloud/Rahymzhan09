#!/usr/bin/env python3
"""Стирает с видео неподвижную красную плашку с ценой (LaMa), место находит сам.
tazala.py видео.mp4 lama_fp32.onnx чистое.mp4 [x0,x1,y0,y1]"""
import sys, subprocess, multiprocessing, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
STEP = 5
def init(mod, sz):
    global s, z; import onnxruntime as ort; cv2.setNumThreads(1)
    o = ort.SessionOptions(); o.intra_op_num_threads = 1; s = ort.InferenceSession(mod, o); z = sz
def lama(p):
    x0, x1, y0, y1 = z; m = np.zeros((512, 512), 'float32'); m[y0:y1, x0:x1] = 1; i = s.get_inputs()
    r = s.run(None, {i[0].name: p[..., ::-1].transpose(2, 0, 1)[None].astype('float32')/255, i[1].name: m[None, None]})[0][0]
    q = p.copy(); q[m > 0] = r.transpose(1, 2, 0)[..., ::-1].clip(0, 255)[m > 0]; return q
def flow(a):  # движение считаем вокруг плашки и плавно продолжаем внутрь
    p, q = a; x0, x1, y0, y1 = z; m = np.zeros((512, 512), 'uint8'); m[y0:y1, x0:x1] = 255
    g = [cv2.cvtColor(cv2.inpaint(t, m, 5, cv2.INPAINT_TELEA), cv2.COLOR_BGR2GRAY) for t in (p, q)]
    f = cv2.calcOpticalFlowFarneback(*g, None, .5, 4, 31, 3, 7, 1.5, 0); w = (m == 0).astype('float32')
    n = cv2.GaussianBlur(w, (0, 0), 14)+1e-6; b = cv2.GaussianBlur(f*w[..., None], (0, 0), 14)/n[..., None]
    f[m > 0] = b[m > 0]; return f
def one(a):
    p, pa, A, pb, B, u = a; y, x = np.mgrid[0:512, 0:512].astype('float32'); out = 0
    for k, c, w in ((pa, A, 1-u), (pb, B, u)):
        f = flow((p, k)); out = out+w*cv2.remap(c, x+f[..., 0], y+f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(float)
    return out.clip(0, 255).astype('uint8')
if __name__ == '__main__':
    v, mod, out = sys.argv[1:4]; c = cv2.VideoCapture(v); fps = c.get(5); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    H, W = F[0].shape[:2]; n = len(F)
    if len(sys.argv) > 4: x0, x1, y0, y1 = map(int, sys.argv[4].split(','))
    else:
        A = np.array(F[::max(1, n//25)]).astype(int); r = ((A[..., 2] > 195) & (A[..., 1] < 105) & (A[..., 0] < 105)).mean(0) > .9
        if r.sum() < 800: sys.exit('Красной плашки не нашёл')
        y, x = np.where(r); x0, x1, y0, y1 = x.min()-10, x.max()+11, y.min()-9, y.max()+10
    print('плашка', x0, x1, y0, y1, 'кадров', n, flush=True)
    X = int(np.clip((x0+x1)//2-256, 0, W-512)); Y = int(np.clip((y0+y1)//2-256, 0, H-512)); box = (x0-X, x1-X, y0-Y, y1-Y)
    P = [f[Y:Y+512, X:X+512] for f in F]; sm = [cv2.resize(cv2.cvtColor(f, 6), (90, 160)).astype(float) for f in F]
    e = [0]+[i for i in range(1, n) if np.abs(sm[i]-sm[i-1]).mean() > 14]+[n]
    keys = sorted({k for a, b in zip(e, e[1:]) for k in [*range(a, b, STEP), b-1]}); print('ключей', len(keys), flush=True)
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn"), initializer=init, initargs=(mod, box)) as ex:
        C = {}
        for j, (k, r) in enumerate(zip(keys, ex.map(lama, [P[k] for k in keys]))):
            C[k] = r
            if j % 10 == 0: print(j, flush=True)
        J = [i for i in range(n) if i not in C]; a = []
        for i in J:
            p, q = max(k for k in keys if k < i), min(k for k in keys if k > i); a.append((P[i], P[p], C[p], P[q], C[q], (i-p)/(q-p)))
        C.update(zip(J, ex.map(one, a)))
    x0, x1, y0, y1 = box; M = np.zeros((512, 512), 'float32'); M[y0:y1, x0:x1] = 1; M = np.minimum(1, cv2.GaussianBlur(M, (0, 0), 1.5)*1.0)[..., None]
    M[y0+4:y1-4, x0+4:x1-4] = 1
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', v, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    for i in range(n):
        F[i][Y:Y+512, X:X+512] = (P[i]*(1-M)+C[i]*M).astype('uint8'); p.stdin.write(F[i].tobytes())
    p.stdin.close(); sys.exit(p.wait())
