"""Capture the published offline tour, including its GLSL and original poses.

Run with Python 3 + NumPy on Linux with Mesa EGL, GL and FFmpeg. Does not
open Blender. The only source is the saved self-contained HTML player.
"""
import base64
import ctypes as ct
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import zlib

import numpy as np

W, H = 896, 504
FPS = 24
cuts = [1, 121, 265, 361, 529]
page = (Path(__file__).resolve().parents[1] / '五镜三维预演.html').read_text()
world = json.loads(page.split('const data=', 1)[1].split(';\nconst $=', 1)[0])
audio = base64.b64decode(page.split('data:audio/mpeg;base64,', 1)[1].split('"', 1)[0])
assert len(world['cameras']) == 720 and len(world['actors']) >= 27 and world['rev'] in (16, 17, 18)
codes = dict(re.findall(r'const (\w+)=`(.*?)`;', page, re.S))
del page

os.environ.setdefault('EGL_PLATFORM', 'surfaceless')
os.environ.setdefault('LP_NUM_THREADS', '4')
e = ct.CDLL('libEGL.so.1')
g = ct.CDLL('libGL.so.1')
P, I, S, F = ct.c_void_p, ct.c_int, ct.c_char_p, ct.c_float


def bind(lib, name, result, *types):
    f = getattr(lib, name)
    f.argtypes, f.restype = types, result
    return f


def context():
    d = bind(e, 'eglGetDisplay', P, P)(None)
    assert bind(e, 'eglInitialize', I, P, P, P)(d, None, None)
    attrs = (I * 11)(0x3033, 1, 0x3040, 0x40, 0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3038)
    config, count = P(), I()
    assert bind(e, 'eglChooseConfig', I, P, P, P, I, P)(d, attrs, ct.byref(config), 1, ct.byref(count))
    assert count.value == 1
    ctx = bind(e, 'eglCreateContext', P, P, P, P, P)(d, config, None, (I*3)(0x3098, 3, 0x3038))
    surf = bind(e, 'eglCreatePbufferSurface', P, P, P, P)(d, config, (I*5)(0x3057, W, 0x3056, H, 0x3038))
    assert surf and ctx and bind(e, 'eglMakeCurrent', I, P, P, P, P)(d, surf, surf, ctx)
    print(bind(g, 'glGetString', S, I)(0x1f02), g.glGetString(0x1f01), flush=True)
    bind(g, 'glGetUniformLocation', I, I, S)
    bind(g, 'glUniform1f', None, I, F)
    bind(g, 'glUniform3f', None, I, F, F, F)
    bind(g, 'glUniform2f', None, I, F, F)
    bind(g, 'glUniform4f', None, I, F, F, F, F)
    bind(g, 'glClearColor', None, F, F, F, F)
    g.glViewport(0, 0, W, H)


def program(v, f):
    p = g.glCreateProgram()
    status = I()
    msg = ct.create_string_buffer(4096)
    for kind, name in [(0x8B31, v), (0x8B30, f)]:
        shader = g.glCreateShader(kind)
        code = S(codes[name].encode())
        g.glShaderSource(shader, 1, ct.byref(code), None)
        g.glCompileShader(shader)
        g.glGetShaderiv(shader, 0x8B81, ct.byref(status))
        g.glGetShaderInfoLog(shader, len(msg), None, msg)
        assert status.value, msg.value
        g.glAttachShader(p, shader)
    g.glLinkProgram(p)
    g.glGetProgramiv(p, 0x8B82, ct.byref(status))
    g.glGetProgramInfoLog(p, len(msg), None, msg)
    assert status.value, msg.value
    return p


def loc(p, name):
    return g.glGetUniformLocation(p, name.encode())


def new(gen):
    value = I()
    gen(1, ct.byref(value))
    return value.value


def make_sun():
    target = new(g.glGenFramebuffers)
    g.glBindFramebuffer(0x8D40, target)
    g.glActiveTexture(0x84C2)
    tex = new(g.glGenTextures)
    g.glBindTexture(0xDE1, tex)
    g.glTexStorage2D(0xDE1, 1, 0x81A6, 2048, 2048)
    for k in [0x2800, 0x2801]:
        g.glTexParameteri(0xDE1, k, 0x2600)
    for k in [0x2802, 0x2803]:
        g.glTexParameteri(0xDE1, k, 0x812F)
    g.glFramebufferTexture2D(0x8D40, 0x8D00, 0xDE1, tex, 0)
    g.glDrawBuffers(1, ct.byref(I(0)))
    g.glReadBuffer(0)
    assert g.glCheckFramebufferStatus(0x8D40) == 0x8CD5
    return target


def static_shadow(j, buf):
    g.glBindFramebuffer(0x8D40, sunbuf)
    g.glViewport(0, 0, 2048, 2048)
    g.glEnable(0xB71)
    g.glClear(0x0100)
    g.glUseProgram(solar)
    g.glUniform1i(loc(solar, 'zone'), j)
    g.glBindBuffer(0x8892, buf)
    g.glEnableVertexAttribArray(0)
    g.glVertexAttribPointer(0, 3, 0x1406, 0, 16, None)
    g.glDrawArrays(4, 0, world['stats'][j]*3)
    g.glViewport(0, 0, W, H)
    assert g.glGetError() == 0


def make_target():
    target = new(g.glGenFramebuffers)
    g.glBindFramebuffer(0x8D40, target)
    for slot, fmt, kind in [(0, 0x8058, 0x8CE0), (1, 0x81A6, 0x8D00)]:
        g.glActiveTexture(0x84C0 + slot)
        texture = new(g.glGenTextures)
        g.glBindTexture(0xDE1, texture)
        g.glTexStorage2D(0xDE1, 1, fmt, W, H)
        for k in [0x2800, 0x2801]:
            g.glTexParameteri(0xDE1, k, 0x2600)
        for k in [0x2802, 0x2803]:
            g.glTexParameteri(0xDE1, k, 0x812F)
        g.glFramebufferTexture2D(0x8D40, kind, 0xDE1, texture, 0)
    assert g.glCheckFramebufferStatus(0x8D40) == 0x8CD5
    return target


def upload(a, kind=0x8892):
    buf = new(g.glGenBuffers)
    g.glBindBuffer(kind, buf)
    g.glBufferData(kind, a.nbytes, P(a.ctypes.data), 0x88E4)
    return buf


def unpack(s):
    return zlib.decompress(base64.b64decode(s))


def static_mesh(s, n):
    raw = unpack(s)
    data = np.empty((n, 3, 4), '<f4')
    cols = data.view('u1')
    k = pos = 0
    while pos < len(raw):
        count = int.from_bytes(raw[pos:pos+4], 'little')
        box = np.frombuffer(raw, '<f4', 6, pos + 4)
        pos += 28
        coords = np.ndarray((count, 3, 3), '<u2', raw, pos, (22, 6, 2))
        data[k:k+count, :, :3] = box[:3] + coords * (box[3:].astype(float) / 65535)
        cols[k:k+count, :, 12:] = np.ndarray((count, 1, 4), 'u1', raw, pos+18, (22, 0, 1))
        pos += 22 * count
        k += count
    assert k == n and pos == len(raw)
    return upload(data)


def prepare(m):
    q = np.frombuffer(unpack(m['pos']), '<u2').reshape(-1, m['size'] // 3, 3)
    m['v'] = np.float32(np.array(m['low']) + np.array(m['step']) * q / 65535)
    if 'paint' in m: m['dye'] = upload(np.frombuffer(unpack(m['paint']), 'u1'))
    m['idx'] = np.frombuffer(unpack(m['ind']), '<u4')
    m['buf'] = upload(m['idx'], 0x8893)
    if 'dye' in m: m['normal_buf'] = new(g.glGenBuffers)


def view(p, frame):
    g.glUseProgram(p)
    cam = world['cameras'][frame - 1]
    for i, name in enumerate(('at', 'across', 'above', 'forward')):
        g.glUniform3f(loc(p, name), *cam[3*i:3*i+3])
    for name, value in [('k', cam[12]), ('shift', cam[13]), ('tick', frame / FPS), ('upper', int(frame >= 361))]:
        g.glUniform1f(loc(p, name), value)



def decode(s,t):return np.frombuffer(unpack(s),t)

def deform(m,q,k):
    if 'skin' not in m:return q
    sk=m['skin']
    if 'compiled' not in sk:
        a=decode(sk['links'],'<f4').reshape(-1,3)
        mats=decode(sk['poses'],'<f4').reshape(-1,sk['stride']//12,3,4)
        sk['compiled']=(a[:,0].astype(int),a[:,1].astype(int),a[:,2:],mats)
    i,j,w,frames=sk['compiled']
    M=frames[k,j]
    new=np.zeros_like(q)
    np.add.at(new,i,(np.einsum('nij,nj->ni',M[:,:,:3],q[i])+M[:,:,3])*w)
    return new

def actor(a, row, k):
    m = world['meshes'][a['mesh']]
    v = m['v']
    q = v[0].copy()
    for idx, weight in zip(row[16::2], row[17::2]):
        q += weight * (v[idx] - v[0])
    g.glUniformMatrix4fv(loc(scene, 'model'), 1, 0, (F*16)(*row[:16]))
    q = deform(m,q,k)
    g.glUniform1i(loc(scene,'painted'),int('dye' in m))
    if 'dye' in m:
        g.glBindBuffer(0x8892,m['dye'])
        g.glEnableVertexAttribArray(2)
        g.glVertexAttribPointer(2,4,0x1401,1,0,None)
        a,b,c = q[m['idx'].reshape(-1,3).T]
        n = np.cross(b-a,c-a)
        avg = np.stack([np.bincount(m['idx'],weights=np.repeat(t,3),minlength=len(q)) for t in n.T],axis=1)
        normal = np.ascontiguousarray(avg/np.maximum(np.linalg.norm(avg,axis=1)[:,None],1.e-16),'f')
        g.glBindBuffer(0x8892,m['normal_buf'])
        g.glEnableVertexAttribArray(3)
        g.glBufferData(0x8892,normal.nbytes,P(normal.ctypes.data),0x88E8)
        g.glVertexAttribPointer(3,3,0x1406,0,0,None)
        g.glBindBuffer(0x8892,dynamic)
    g.glBufferData(0x8892, q.nbytes, P(q.ctypes.data), 0x88E8)
    g.glBindBuffer(0x8893, m['buf'])
    offset = 0
    for n, color in zip(m['counts'], m['palette']):
        g.glUniform4f(loc(scene, 'ink'), *(u / 255 for u in color))
        g.glDrawElements(4, n, 0x1405, P(offset))
        offset += 4 * n
    if 'dye' in m:
        g.glDisableVertexAttribArray(2)
        g.glDisableVertexAttribArray(3)


def play(j, buf, frame):
    g.glBindFramebuffer(0x8D40, fbo)
    g.glEnable(0xB71)
    g.glClearColor(.5, .61, .69, 1.)
    g.glClear(0x4100)
    view(scene, frame)
    for name,point in zip(('firstRoot','secondRoot'),world['roots'][frame-1]):
        g.glUniform3f(loc(scene,name),*point)
    g.glUniform1i(loc(scene, 'zone'), j)
    g.glUniform1i(loc(scene, 'field'), 2)
    g.glBindBuffer(0x8892, buf)
    g.glEnableVertexAttribArray(0)
    g.glEnableVertexAttribArray(1)
    g.glVertexAttribPointer(0, 3, 0x1406, 0, 16, None)
    g.glVertexAttribPointer(1, 4, 0x1401, 1, 16, P(12))
    g.glUniformMatrix4fv(loc(scene, 'model'), 1, 0, (F*16)(*np.eye(4).ravel()))
    g.glUniform1i(loc(scene, 'skin'), 0)
    g.glDrawArrays(4, 0, world['stats'][j]*3)
    g.glDisableVertexAttribArray(1)
    g.glUniform1i(loc(scene, 'skin'), 1)
    g.glBindBuffer(0x8892, dynamic)
    g.glVertexAttribPointer(0, 3, 0x1406, 0, 0, None)
    for a in world['actors']:
        k = frame - a['start']
        if 0 <= k < len(a['frames']):
            actor(a, a['frames'][k], k)
    g.glDisableVertexAttribArray(0)
    if j < 3:
        g.glEnable(0xBE2)
        g.glBlendFunc(0x302, 0x303)
        g.glDepthMask(0)
        view(particle, frame)
        g.glUniform1f(loc(particle, 'pass'), j)
        g.glDrawArrays(0, 0, 680 if j == 2 else 9100)
        g.glDepthMask(1)
        g.glDisable(0xBE2)
    g.glBindFramebuffer(0x8D40, 0)
    g.glDisable(0xB71)
    view(screen, frame)
    g.glUniform1i(loc(screen, 'screenC'), 0)
    g.glUniform1i(loc(screen, 'screenZ'), 1)
    g.glUniform2f(loc(screen, 'pixel'), 1/W, 1/H)
    g.glDrawArrays(4, 0, 3)
    g.glReadPixels(0, 0, W, H, 0x1908, 0x1401, P(pixels.ctypes.data))
    err = g.glGetError()
    assert not err, (frame, hex(err))
    assert g.glGetError() == 0
    return pixels


if __name__ == '__main__':
    out = Path(sys.argv[1])
    if out.exists():
        raise FileExistsError(out)
    context()
    scene = program('vertex', 'surface')
    screen = program('quad', 'finish')
    particle = program('flakes', 'flecks')
    solar = program('sunlight', 'matte')
    sunbuf = make_sun()
    fbo = make_target()
    dynamic = new(g.glGenBuffers)
    for m in world['meshes']:
        prepare(m)
    pixels = np.empty((H, W, 4), 'u1')
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        sound = Path(tmp) / 'source.mp3'
        sound.write_bytes(audio)
        cmd = ['ffmpeg', '-n', '-nostdin', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0', '-i', str(sound),
               '-vf', 'vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
               '-c:v', 'libx264', '-crf', '19', '-threads', '2', '-preset', 'fast',
               '-profile:v', 'main', '-level', '3.1', '-g', '48', '-force_key_frames', '5,11,15,22',
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
               '-af', 'afade=t=out:st=29.5:d=0.5', '-c:a', 'aac', '-b:a', '160k', '-ac', '2',
               '-ar', '48000', '-t', '30', '-movflags', '+faststart',
               '-metadata', f"title=云阙 · 渡愿 R{world['rev']} | 五镜三维预演", str(out)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff:
            for shot, (first, end) in enumerate(zip(cuts, cuts[1:] + [721])):
                mesh = static_mesh(world['shots'][shot], world['stats'][shot])
                static_shadow(shot, mesh)
                for frame in range(first, end):
                    ff.stdin.write(play(shot, mesh, frame))
                    if frame == first or frame % 24 == 0:
                        print('frame', frame, round(time.monotonic() - started, 2), 's', flush=True)
                g.glDeleteBuffers(1, ct.byref(I(mesh)))
            ff.stdin.close()
            if ff.wait():
                raise RuntimeError('FFmpeg failed')
