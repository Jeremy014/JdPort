import os, re, sys, math, time, shutil, zipfile, secrets, tempfile, threading, subprocess, hmac, hashlib, base64, io
from flask import Flask, request, jsonify, send_file, send_from_directory, abort

BASE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(BASE, 'core')
ENGINE = next((p for p in (os.path.join(CORE, 'engine.pyc'), os.path.join(CORE, 'engine.py'))
               if os.path.isfile(p)), None)
WORK = os.path.join(tempfile.gettempdir(), 'port_jobs')
os.makedirs(WORK, exist_ok=True)

app = Flask(__name__, static_folder=None)
app.config['MAX_CONTENT_LENGTH'] = 96 * 1024 * 1024

JOBS = {}
SLOTS = threading.Semaphore(int(os.environ.get('MAX_JOBS', 1)))
TIMEOUT = 40 * 60
KEEP = 30 * 60

ADMIN = os.environ.get('ADMIN_KEY', '')
REVOKED = {re.sub(r'[^A-Z0-9]', '', x.upper()) for x in os.environ.get('REVOKED', '').split(',') if x.strip()}


def _norm(v):
    return re.sub(r'[^A-Z0-9]', '', str(v or '').upper())


def _mk(dev):
    return hmac.new(ADMIN.encode(), b'dev:' + dev.encode(), hashlib.sha256).hexdigest()[:16].upper()


def _valid(dev, key):
    dev, key = _norm(dev), _norm(key)
    if len(ADMIN) < 16 or len(dev) != 12 or dev in REVOKED:
        return False
    return hmac.compare_digest(_mk(dev), key)


GH_TOKEN = os.environ.get('GH_TOKEN', '')
GH_REPO = os.environ.get('GH_REPO', '')
GH_BRANCH = os.environ.get('GH_BRANCH', 'main')
GH_API = os.environ.get('GH_API', 'https://api.github.com')
REMOTE = bool(GH_TOKEN and GH_REPO)
UPLOADS = threading.Semaphore(2)

STAGES = [(None, 3), ('VERIFY:', 50), ('UPRES [HD]', 58),
          ('Nasulat (HD)', 78), ('UPRES [SD]', 82), ('Nasulat (SD)', 96)]


class Fail(Exception):
    pass


ERRORS = [
    (r'ZLIB chunk', 'Corrupt or incomplete IFF file'),
    (r'Hindi ito 2K IFF', 'Not a valid 2K IFF file'),
    (r'Kulang ang chunks', 'IFF file is incomplete'),
    (r"chunk table|'end' field", 'Unsupported 2K20 file layout'),
    (r'HiHead submesh', 'Head mesh not found - wrong file?'),
    (r'position array', 'Head mesh not found - files swapped?'),
    (r'Walang katumbas ang balat', 'Skin mesh does not match the 2K14 file'),
    (r'HINDI mahanap ang diffuse', 'Diffuse texture not found in 2K14 file'),
    (r'Kulang ang (DXT\d|BGRA) data', 'Texture data is truncated'),
    (r'format ng 2K14 texture', 'Unsupported 2K14 texture format'),
    (r'Pillow', 'Pillow is not installed on the runner'),
    (r'auto-locate', 'Cannot locate textures in the 2K20 file'),
    (r'na-locate na 2K14 texture', 'Cannot locate the 2K14 texture'),
    (r'VERIFY FAILED', 'Verification failed'),
    (r'Walang na-convert na texture', 'No texture was converted'),
    (r'HD_RES', 'Invalid resolution'),
    (r'hindi mahanap', 'Input file not found'),
    (r'Kailangan ang --src', 'Missing 2K14 file'),
    (r'MemoryError|Cannot allocate memory', 'Out of memory'),
    (r'Invalid resolution', 'Invalid resolution'),
]
HINTS = {401: 'bad token', 403: 'access denied or rate limited', 404: 'repo or workflow not found',
         422: 'request rejected', 429: 'rate limited'}


def short_error(raw):
    line = ''
    for l in reversed(str(raw or '').splitlines()):
        if l.strip():
            line = l.strip()
            break
    for pat, msg in ERRORS:
        if re.search(pat, line):
            return msg
    m = re.match(r'(\w+(?:Error|Exception))\b', line)
    if m:
        return f'Conversion failed ({m.group(1)})'
    if line:
        print('[unmapped error] ' + line[:160], file=sys.stderr)
    return 'Conversion failed'


def _pct(j):
    i = j['stage']
    lo = STAGES[i][1]
    hi = STAGES[i + 1][1] - 1 if i + 1 < len(STAGES) else 99
    return lo + (hi - lo) * (1 - math.exp(-(time.time() - j['stage_t']) / 25.0))


def _run(jid):
    j = JOBS[jid]
    with SLOTS:
        j.update(state='running', stage=0, stage_t=time.time())
        timer = None
        try:
            env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1')
            p = subprocess.Popen(
                [sys.executable, '-u', ENGINE, '--src', j['src'], '--dst', j['dst'], j['res']],
                cwd=j['dir'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding='utf-8', errors='replace', env=env)
            timer = threading.Timer(TIMEOUT, p.kill)
            timer.start()
            log = []
            for line in p.stdout:
                log.append(line)
                nxt = j['stage'] + 1
                if nxt < len(STAGES) and STAGES[nxt][0] in line:
                    j['stage'], j['stage_t'] = nxt, time.time()
            rc = p.wait()
            with open(os.path.join(j['dir'], 'log.txt'), 'w', encoding='utf-8') as f:
                f.writelines(log)
            if rc != 0:
                raise Fail(short_error(''.join(log[-6:])))
            res = os.path.join(j['dir'], 'RESULTS')
            files = [os.path.join(r, f) for r, _, fs in os.walk(res) for f in fs
                     if f.lower().endswith('.iff')]
            if not files:
                raise Fail('No result produced')
            zp = os.path.join(j['dir'], 'result.zip')
            with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
                for f in sorted(files):
                    z.write(f, os.path.relpath(f, res))
            j.update(zip=zp, state='done')
        except Exception as e:
            j['err'] = str(e) if isinstance(e, Fail) else 'Server error'
            print(f"[job {jid}] ERROR: {j['err']}" + ('' if isinstance(e, Fail) else f' ({e!r})'[:160]), file=sys.stderr)
            j['state'] = 'error'
        finally:
            if timer:
                timer.cancel()


def _run_remote(jid):
    import requests
    j = JOBS[jid]
    br = 'job-' + jid
    H = {'Authorization': 'Bearer ' + GH_TOKEN, 'Accept': 'application/vnd.github+json',
         'X-GitHub-Api-Version': '2022-11-28'}
    base = f'{GH_API}/repos/{GH_REPO}'

    def api(method, path, retry=(), **kw):
        hdr = dict(H, **kw.pop('headers', {}))
        for k in range(4):
            r = requests.request(method, base + path, headers=hdr, timeout=180, **kw)
            if (r.status_code in (403, 429, 502, 503) or r.status_code in retry) and k < 3:
                time.sleep(float(r.headers.get('Retry-After') or (3 if r.status_code in retry else 15) * (k + 1)))
                continue
            break
        if r.status_code >= 300:
            print(f'[job {jid}] GitHub {method} {path.split("?")[0]} -> {r.status_code} {r.text[:120]}', file=sys.stderr)
            raise Fail(f'GitHub {r.status_code}: ' + HINTS.get(r.status_code, 'request failed'))
        return r

    def pct(v):
        j['pct'] = max(j.get('pct', 0), round(v, 1))

    def why(run):
        try:
            for jb in api('GET', f'/actions/runs/{run}/jobs').json().get('jobs', []):
                for st in jb.get('steps', []):
                    if st.get('conclusion') == 'failure':
                        msg = f"Runner failed at step: {st.get('name', '?')}"
                        try:
                            ls = api('GET', f"/actions/jobs/{jb['id']}/logs").text.splitlines()
                            ls = [re.sub(r'^\S+Z\s+', '', x).replace('##[error]', '').strip() for x in ls]
                            ls = [x for x in ls if re.search(r'(?i)error', x) and not x.startswith('Process completed')]
                            if ls:
                                msg += ' - ' + ls[-1][:80]
                        except Exception:
                            pass
                        return msg[:150]
                for n in api('GET', f"/check-runs/{jb['id']}/annotations").json():
                    if n.get('annotation_level') == 'failure' and n.get('message'):
                        return ('Runner: ' + n['message'].strip().splitlines()[0])[:110]
        except Exception:
            return 'Runner failed before converting'
        return 'Workflow did not start - see Actions tab'

    def push():
        head = api('GET', f'/git/ref/heads/{GH_BRANCH}').json()['object']['sha']
        tree = api('GET', f'/git/commits/{head}').json()['tree']['sha']
        items = []
        for path, f in (('a/' + os.path.basename(j['src']), j['src']), ('b/target.iff', j['dst'])):
            with open(f, 'rb') as fh:
                b64 = base64.b64encode(fh.read())
            body = b'{"encoding":"base64","content":"' + b64 + b'"}'
            del b64
            blob = api('POST', '/git/blobs', data=body, headers={'Content-Type': 'application/json'}).json()['sha']
            del body
            items.append({'path': path, 'mode': '100644', 'type': 'blob', 'sha': blob})
            pct(3 + 2 * len(items))
        t = api('POST', '/git/trees', json={'base_tree': tree, 'tree': items}).json()['sha']
        c = api('POST', '/git/commits', json={'message': 'job', 'tree': t, 'parents': [head]}).json()['sha']
        api('POST', '/git/refs', json={'ref': 'refs/heads/' + br, 'sha': c})
        j['made'] = True

    try:
        j['state'] = 'running'
        pct(3)
        with UPLOADS:
            push()
            pct(9)
            api('POST', '/actions/workflows/convert.yml/dispatches', retry=(404, 422), json={'ref': br, 'inputs': {'id': jid, 'res': j['res']}})
        run, started, t0 = None, None, time.time()
        while time.time() - t0 < TIMEOUT:
            time.sleep(4)
            if run is None:
                rs = api('GET', '/actions/workflows/convert.yml/runs',
                         params={'branch': br, 'event': 'workflow_dispatch', 'per_page': 5}).json()['workflow_runs']
                if not rs:
                    continue
                run = rs[0]['id']
            r = api('GET', f'/actions/runs/{run}').json()
            if r['status'] == 'in_progress' and started is None:
                started = time.time()
            pct(12 + 83 * (1 - math.exp(-(time.time() - started) / (110.0 if j['res'] == '512' else 170.0))) if started else 10)
            if r['status'] == 'completed':
                concl = r['conclusion']
                break
        else:
            raise Fail('Timed out')
        pct(96)
        arts = api('GET', f'/actions/runs/{run}/artifacts').json()['artifacts']
        if not arts:
            raise Fail(why(run) if concl != 'success' else 'No result produced')
        aid = arts[0]['id']
        z = api('GET', f'/actions/artifacts/{aid}/zip')
        try:
            api('DELETE', f'/actions/artifacts/{aid}')
        except Exception:
            pass
        with zipfile.ZipFile(io.BytesIO(z.content)) as zf:
            names = zf.namelist()
            if concl != 'success' or 'result.zip' not in names:
                raise Fail(short_error(zf.read('error.txt').decode('utf-8', 'replace')) if 'error.txt' in names else 'Conversion failed')
            data = zf.read('result.zip')
        zp = os.path.join(j['dir'], 'result.zip')
        with open(zp, 'wb') as fh:
            fh.write(data)
        j.update(zip=zp, state='done')
    except Exception as e:
        j['err'] = str(e) if isinstance(e, Fail) else 'Server error'
        print(f"[job {jid}] ERROR: {j['err']}" + ('' if isinstance(e, Fail) else f' ({e!r})'[:160]), file=sys.stderr)
        j['state'] = 'error'
    finally:
        if j.get('made'):
            try:
                api('DELETE', f'/git/refs/heads/{br}')
            except Exception:
                pass


def _sweep():
    now = time.time()
    for k in [k for k, v in JOBS.items() if now - v['t'] > KEEP]:
        shutil.rmtree(JOBS[k]['dir'], ignore_errors=True)
        JOBS.pop(k, None)


@app.after_request
def _headers(r):
    r.headers['Cache-Control'] = 'no-store'
    r.headers['X-Content-Type-Options'] = 'nosniff'
    return r


@app.get('/')
def index():
    return send_from_directory(os.path.join(BASE, 'web'), 'index.html')


@app.post('/api/convert')
def convert():
    _sweep()
    if not _valid(request.form.get('device'), request.form.get('key')):
        return jsonify(error=1), 403
    if sum(1 for v in JOBS.values() if v['state'] in ('queued', 'running')) >= 30:
        return jsonify(error=1), 503
    a, b = request.files.get('src'), request.files.get('dst')
    res = request.form.get('res', '512')
    if res not in ('512', '1024'):
        return jsonify(error=1), 400
    if not (REMOTE or ENGINE) or not a or not b:
        return jsonify(error=1), 400
    if not (a.filename or '').lower().endswith('.iff') or not (b.filename or '').lower().endswith('.iff'):
        return jsonify(error=1), 400
    jid = secrets.token_urlsafe(12)
    d = os.path.join(WORK, jid)
    os.makedirs(os.path.join(d, 'a'))
    os.makedirs(os.path.join(d, 'b'))
    stem = re.sub(r'[^A-Za-z0-9_-]', '_', os.path.splitext(os.path.basename(a.filename))[0])[:60] or 'src'
    src = os.path.join(d, 'a', stem + '.iff')
    dst = os.path.join(d, 'b', 'target.iff')
    a.save(src)
    b.save(dst)
    if os.path.getsize(src) < 1024 or os.path.getsize(dst) < 1024:
        shutil.rmtree(d, ignore_errors=True)
        return jsonify(error=1), 400
    JOBS[jid] = dict(state='queued', dir=d, src=src, dst=dst, name=stem, res=res,
                     stage=0, stage_t=time.time(), t=time.time())
    threading.Thread(target=_run_remote if REMOTE else _run, args=(jid,), daemon=True).start()
    return jsonify(id=jid)


@app.post('/api/activate')
def activate():
    d = request.get_json(silent=True) or {}
    return jsonify(ok=_valid(d.get('device'), d.get('key')))


@app.get('/admin')
def admin():
    return send_from_directory(os.path.join(BASE, 'web'), 'admin.html')


@app.post('/api/admin/key')
def admin_key():
    d = request.get_json(silent=True) or {}
    dev = _norm(d.get('device'))
    if len(ADMIN) < 16 or len(dev) != 12 or not hmac.compare_digest(str(d.get('admin', '')).encode(), ADMIN.encode()):
        return jsonify(error=1), 403
    k = _mk(dev)
    return jsonify(key='-'.join(k[i:i + 4] for i in range(0, 16, 4)))


@app.get('/api/status/<jid>')
def status(jid):
    j = JOBS.get(jid)
    if not j:
        abort(404)
    pct = {'queued': 0, 'done': 100}.get(j['state'], j['pct'] if 'pct' in j else round(_pct(j), 1))
    return jsonify(state=j['state'], pct=pct, err=j.get('err', ''))


@app.get('/api/zip')
def zip_all():
    ids = [i for i in request.args.get('ids', '').split(',') if i][:10]
    out, names = tempfile.TemporaryFile(), set()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as zo:
        for k, i in enumerate(ids):
            j = JOBS.get(i)
            if not j or j['state'] != 'done':
                continue
            with zipfile.ZipFile(j['zip']) as zi:
                for m in zi.namelist():
                    if m.endswith('/'):
                        continue
                    n = m if m not in names else f'{k + 1}/{m}'
                    names.add(n)
                    zo.writestr(n, zi.read(m))
    if not names:
        abort(404)
    out.seek(0)
    return send_file(out, as_attachment=True, download_name='PORTED.zip', mimetype='application/zip')


@app.get('/api/download/<jid>')
def download(jid):
    j = JOBS.get(jid)
    if not j or j['state'] != 'done':
        abort(404)
    return send_file(j['zip'], as_attachment=True, download_name=j['name'] + '_PORTED.zip')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8000)), threaded=True)
