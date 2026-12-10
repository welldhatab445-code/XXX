import sys, subprocess, os

def auto_install(pkgs):
    for p in pkgs:
        try:
            __import__(p)
        except ImportError:
            pip_name = {'Crypto': 'pycryptodome'}.get(p, p)
            print(f'[AMANE] Installing {pip_name}...', flush=True)
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', pip_name])

auto_install(['requests', 'urllib3', 'Crypto'])

import json, random, time, requests, base64, re, urllib3, hashlib, platform, getpass, pathlib, threading
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5, AES
from Crypto.Random import get_random_bytes

class Colors:
    END = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    PURPLE = '\033[95m'
    BOLD = '\033[1m'

def cprint(text, color=Colors.CYAN, end='\n'):
    print(f'{color}{Colors.BOLD}{text}{Colors.END}', end=end, flush=True)

M = {
    'start': '========================================\n           AMANE AUTH SYSTEM            \n========================================',
    'login_ok': '[+] Login OK. Welcome, Amane.',
    'auth_fail': 'Auth Failed: {}',
    'conn_err': 'Connection error: {}',
    'http_err': 'HTTP {}: {}',
    'json_err': 'JSON parse error',
    'relogin_ok': '[+] Relogin OK',
    'token_login_err': 'Invalid token or device ID.',
    'token_need_device': 'Device ID required for token login.',
    'token_login_numeric': 'Login must be numeric (user ID) for token.',
    'pass_long': 'Password too long (max 16 chars).',
    'auth_2fa': '2FA active (token is null)',
    'sign_expired': 'Incorrect system time set on device (sign expired).',
    'session_expired': 'Session expired or invalid. Performing full login...',
    'engines_ok': 'Engine Versions: {}',
    'engines_fail': 'Failed to get Current Engine Versions.',
    'no_group': '[-] You are not currently in any groups.',
}

PUB_KEY_PEM = (
    b"-----BEGIN PUBLIC KEY-----\n"
    b"MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCLzlsA+3wXCAph80r/xs1bWhVrsJSOQmSBTA0GaBpVIzXqFBaibDmYA3WJDM9rcQ7KpYSyrJ02iFlsN43RnizrHfS+xPtdwuxBQ2Clow5cYPZucqQYL9HIlbBLoighH2eGQqGlVadL7r384iKTz9mmckSUa8hhJzS+WwUAqVO3DwIDAQAB\n"
    b"-----END PUBLIC KEY-----"
)
KEY_PAIRS = [
    ("6aDtpIdzQdgGwrpP6HzuPA", "9EuDKGtoWAOWoQH1cRng-d5ihNN60hkGLaRiaZTk-6s"),
    ("h0jCHbhVd9Fpkx-FGkxeRw", "lOTB7DNdMMpdyUO-psJ5b2ivYGmU5RAy6j6bkpoMYcs"),
    ("dM9XM3sxjfVI6AC77GS9rw", "6aNQVhd8pP-Gg7_xM2PTEp92G-77tzHGnPKrwslxmAg"),
]
DEVICE_ID = "E0-8F-4C-8D-E2-1C"
BMG_SIGN = "xEGRkZHZJbCH+27N+LBJxktf57OrioeTvwcAUumrFhQ="
ENGINE_VERSIONS = {}
APK_URL = None
_engine_fetched = False
SESSION_FILE = 'session.amane'
DEBUG = True

DEFAULT_LOGIN = "SukunaPortal"
DEFAULT_PASS = "SukunaHu77"
AUTO_TEXTS = ["AmaneGod", "AmaneOwnsBadBoy"]

saved_login = None
saved_pass = None
saved_device = None

ACTIVE_NC_TASKS = {}
NC_LOCK = threading.Lock()

def debug_try(msg):
    if DEBUG:
        cprint(f'[TRY]: {msg}', Colors.BLUE)

def to_json(o): return json.dumps(o, separators=(',', ':'))
def md5(d): return hashlib.md5(d.encode()).hexdigest()
def rand_hex(l): return ''.join(random.choices('0123456789abcdef', k=l))

def enc_pass(p):
    key = RSA.import_key(PUB_KEY_PEM)
    cipher = PKCS1_v1_5.new(key)
    encrypted = cipher.encrypt(p.encode())
    return base64.b64encode(encrypted).decode()

def pick_keys(): return random.choice(KEY_PAIRS)

def _session_key():
    try: user = getpass.getuser()
    except Exception: user = ''
    base = (platform.node() + user + 'AMANE_SESSION_SALT_v1').encode('utf-8', 'ignore')
    return hashlib.sha256(base).digest()[:32]

def _encrypt_session(payload: bytes) -> str:
    key = _session_key()
    nonce = get_random_bytes(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ct, tag = cipher.encrypt_and_digest(payload)
    return 'enc:' + base64.b64encode(nonce + tag + ct).decode('ascii')

def _decrypt_session(s: str) -> bytes:
    raw = base64.b64decode(s[4:])
    nonce, tag, ct = raw[:12], raw[12:28], raw[28:]
    cipher = AES.new(_session_key(), AES.MODE_GCM, nonce=nonce)
    return cipher.decrypt_and_verify(ct, tag)

def fetch_device_list():
    try:
        r = requests.get(
            'https://pastebin.com/raw/yYnpiH51',
            headers={'User-Agent': 'vse.taki.wizard', 'Host': 'pastebin.com'},
            timeout=10,
        )
        if r.status_code != 200:
            return []
        return re.findall(r'{"device":\s*"([^"]+)",\s*"signature":\s*"([^"]+)"}', r.text)
    except requests.RequestException as e:
        cprint(f'device list fetch error: {e}', Colors.RED)
        return []

def pick_random_device():
    devices = fetch_device_list()
    if not devices:
        return None, None
    return random.choice(devices)

def _sign(path, params=None, body=None, device=None, ak=None, sk=None):
    params = params or {}
    body = body or ''
    if ak is None or sk is None:
        ak, sk = pick_keys()
    n = rand_hex(32)
    t = str(int(time.time()))
    ps = '&'.join(f'{k}={params[k]}' for k in sorted(params))
    base = ak + path + n + t + ps + body + sk
    first = md5(base)
    final = md5(first + device) if device else first
    return n, t, final

class Ctx:
    def __init__(self):
        self.s = requests.Session()
        self.token = None
        self.uid = None
        self.device = DEVICE_ID
        self.sign = BMG_SIGN

    def req(self, method, path, params=None, body=None, extra=None, use_dev=False, host=None, auth=True):
        params = params or {}
        bs = to_json(body) if body else None
        if auth:
            if method == 'POST' and not use_dev and path == '/user/api/v4/account/login':
                device = None
            else:
                device = self.device
        else:
            device = None

        ak, sk = pick_keys()
        n, t, s = _sign(path, params, bs or '', device, ak, sk)
        hdrs = {
            'Host': host or 'gw.sandboxol.com',
            'os': 'android',
            'userdeviceid': self.device,
            'x-apikey': ak,
            'x-nonce': n,
            'x-time': t,
            'x-sign': s,
            'x-urlpath': path,
            'user-agent': 'okhttp/4.12.0',
        }
        if auth:
            hdrs.update({
                'userid': str(self.uid) if self.uid else '',
                'access-token': str(self.token) if self.token else '',
                'manufacturer': 'WZRD_2412DPC0AG',
                'package_name_en': 'com.sandboxol.blockymods',
                'brand': 'WZRD',
                'model': '2412DPC0AG',
                'devicemodel': '2412DPC0AG',
            })
        if bs:
            hdrs['content-type'] = 'application/json; charset=UTF-8'
        if extra:
            hdrs.update(extra)

        q = '&'.join(f'{k}={v}' for k, v in sorted(params.items()))
        url = f'https://gw.sandboxol.com{path}{f"?{q}" if q else ""}'
        debug_try(f'{method} {url}')

        for attempt in range(3):
            try:
                r = self.s.request(method, url, headers=hdrs, data=bs, timeout=15)
                break
            except requests.RequestException as e:
                if attempt == 2:
                    cprint(M['conn_err'].format(e), Colors.RED)
                    return None
                time.sleep(1)

        if r.status_code == 401:
            return 401
        if r.status_code == 403:
            try:
                reason = r.json().get('data', {}).get('stopReason') or r.json().get('message', 'Unknown')
            except (ValueError, KeyError):
                reason = 'Account banned'
            cprint(M['auth_fail'].format(reason), Colors.RED)
            return 403
        if r.status_code != 200:
            try:
                err = r.json()
                if err.get('code') == 6:
                    cprint('Token expired (code 6), relogin...', Colors.RED)
                    return 401
                if err.get('code') == 100001 and err.get('message') == 'sign expired':
                    cprint(M['sign_expired'], Colors.RED)
                    return 401
            except ValueError:
                pass
            cprint(M['http_err'].format(r.status_code, r.text[:200]), Colors.RED)
            return None
        try:
            return r.json()
        except ValueError:
            cprint(M['json_err'], Colors.RED)
            return None

ctx = Ctx()

def login(login_str, password, device_id=None):
    global DEVICE_ID, BMG_SIGN
    if password.startswith('eyJ'):
        if not login_str.isdigit():
            return None, None, M['token_login_numeric']
        if not device_id:
            return None, None, M['token_need_device']
        old_t, old_u, old_d = ctx.token, ctx.uid, ctx.device
        old_sign = BMG_SIGN
        ctx.token, ctx.uid, ctx.device = password, login_str, device_id
        test = ctx.req(
            'GET',
            '/friend/api/v2/friends/status',
            {'showBigParty': '1', 'targetId': 224, 'userId': 224},
            auth=True,
        )
        if test == 401 or test is None or test.get('code') != 1:
            ctx.token, ctx.uid, ctx.device = old_t, old_u, old_d
            BMG_SIGN = old_sign
            return None, None, M['token_login_err']
        return password, login_str, None
    else:
        if len(password) > 16:
            return None, None, M['pass_long']
        dev, sgn = pick_random_device()
        if dev is None:
            dev = DEVICE_ID
            sgn = BMG_SIGN
        ctx.device = dev
        DEVICE_ID = dev
        BMG_SIGN = sgn

        ak, sk = pick_keys()
        p = enc_pass(password)
        body = to_json({
            'account': login_str,
            'password': p,
            'tsvAccount': '',
            'tsvPlatform': '',
            'tsvToken': '',
        })
        n, t, s = _sign('/user/api/v4/account/login', body=body, device=None, ak=ak, sk=sk)
        hdrs = {
            'Host': 'gw.sandboxol.com',
            'bmg-device-id': ctx.device,
            'bmg-sign': BMG_SIGN,
            'os': 'android',
            'apptype': 'WZRD-TOOL',
            'x-apikey': ak,
            'x-nonce': n,
            'x-time': t,
            'x-sign': s,
            'manufacturer': 'WZRD_2412DPC0AG',
            'package_name_en': 'com.sandboxol.blockymods',
            'brand': 'WZRD',
            'model': '2412DPC0AG',
            'devicemodel': '2412DPC0AG',
            'x-urlpath': '/user/api/v4/account/login',
            'content-type': 'application/json; charset=UTF-8',
            'user-agent': 'okhttp/4.12.0',
        }
        try:
            r = requests.post(
                'https://gw.sandboxol.com/user/api/v4/account/login',
                headers=hdrs,
                data=body,
                timeout=15,
            )
        except requests.RequestException as e:
            return None, None, str(e)

        if r.status_code != 200:
            return None, None, f'HTTP {r.status_code}: {r.text[:200]}'
        try:
            d = r.json()
        except ValueError:
            return None, None, 'Invalid JSON'
        if d.get('code') != 1:
            return None, None, f'Auth: {d.get("message")}'
        tok = d['data'].get('accessToken')
        if tok is None:
            return None, None, M['auth_2fa']
        return tok, str(d['data']['userId']), None

def relogin():
    cprint('Token expired, relogin...', Colors.RED)
    nt, nu, err = login(saved_login, saved_pass, saved_device if saved_pass and saved_pass.startswith('eyJ') else None)
    if nt is None:
        cprint(M['auth_fail'].format(err), Colors.RED)
        return False
    ctx.token, ctx.uid = nt, nu
    cprint(M['relogin_ok'], Colors.GREEN)
    save_session(saved_login, saved_pass, ctx.device, nt, nu, BMG_SIGN)
    return True

def save_session(login_str, password, device, token, uid, sign):
    data = {
        'login': login_str,
        'password': password,
        'device': device,
        'token': token,
        'uid': uid,
        'timestamp': int(time.time()),
        'sign': sign,
    }
    try:
        blob = _encrypt_session(json.dumps(data).encode('utf-8'))
    except Exception:
        return
    for path in (SESSION_FILE, str(pathlib.Path(os.path.expanduser('~')) / SESSION_FILE)):
        try:
            with open(path, 'w') as f:
                f.write(blob)
            break
        except OSError:
            continue

def load_session():
    for path in (SESSION_FILE, str(pathlib.Path(os.path.expanduser('~')) / SESSION_FILE)):
        if not os.path.exists(path):
            continue
        try:
            with open(path, 'r') as f:
                content = f.read().strip()
        except OSError:
            continue
        if not content:
            continue
        try:
            if content.startswith('{'):
                data = json.loads(content)
            elif content.startswith('enc:'):
                data = json.loads(_decrypt_session(content))
            else:
                continue
            return (
                data.get('login'),
                data.get('password'),
                data.get('device'),
                data.get('token'),
                data.get('uid'),
                data.get('timestamp'),
                data.get('sign'),
            )
        except Exception:
            continue
    return None, None, None, None, None, None, None

def fetch_engine_versions():
    global ENGINE_VERSIONS, APK_URL, _engine_fetched
    if _engine_fetched:
        return True
    try:
        resp = ctx.req('GET', '/config/files/blockymods-official-check-version', auth=False)
        if not resp or resp.get('code') != 1:
            return False
        apk_url = resp.get('data', {}).get('apkUrl')
        if not apk_url:
            return False
        APK_URL = apk_url
        matches = re.findall(r'engine(\d+)-(\d+)', apk_url)
        if not matches:
            return False
        for eng_num, ver in matches:
            ENGINE_VERSIONS[eng_num] = ver
        _engine_fetched = True
        return True
    except Exception:
        return False

def format_engine_versions():
    parts = [
        f'v{k}-{ENGINE_VERSIONS[k]}'
        for k in sorted(ENGINE_VERSIONS.keys(), key=lambda x: int(x) if x.isdigit() else 0)
    ]
    return ', '.join(parts)

def h_get_groups():
    params = {'pageNo': 0, 'pageSize': 50}
    r = ctx.req('GET', '/msg/api/v1/msg/group/chat/list', params=params)
    if r == 401 and relogin():
        r = ctx.req('GET', '/msg/api/v1/msg/group/chat/list', params=params)
    if r in (401, 403) or not r or r.get('code') != 1:
        return []
    d = r.get('data')
    chats = []
    if isinstance(d, list):
        chats = d
    elif isinstance(d, dict):
        for k in ['list', 'chats', 'items', 'rows', 'data']:
            if isinstance(d.get(k), list):
                chats = d.get(k)
                break
        if not chats and isinstance(d.get('pageInfo'), dict):
            pi = d.get('pageInfo')
            for k in ['list', 'items', 'rows', 'data']:
                if isinstance(pi.get(k), list):
                    chats = pi.get(k)
                    break
    return chats

def h_rename_group(group_id, new_name):
    body = {
        'groupId': str(group_id),
        'groupName': str(new_name),
        'inviteStatus': 0,
        'inviterId': int(ctx.uid) if ctx.uid and ctx.uid.isdigit() else 0,
    }
    r = ctx.req('PUT', '/msg/api/v1/msg/group/chat/modify', body=body)
    if r == 401 and relogin():
        r = ctx.req('PUT', '/msg/api/v1/msg/group/chat/modify', body=body)
    return bool(r and isinstance(r, dict) and r.get('code') == 1)

def nc_worker(gid, gname, mode, texts, stop_event):
    while not stop_event.is_set():
        try:
            if mode == 'random':
                rand_num = random.randint(1000, 9999)
                new_name = f"{texts}{rand_num}"
                success = h_rename_group(gid, new_name)
                if success:
                    print(f"[+] [NC] Successfully renamed group {gid} ({gname}) -> {new_name}", flush=True)
                else:
                    print(f"[-] [NC] Failed to rename group {gid} -> Server rejected update.", flush=True)
            elif mode == 'sequence':
                for t in texts:
                    if stop_event.is_set():
                        break
                    success = h_rename_group(gid, t)
                    if success:
                        print(f"[+] [NC] Successfully renamed group {gid} ({gname}) -> {t}", flush=True)
                    else:
                        print(f"[-] [NC] Failed to rename group {gid} -> Server rejected update.", flush=True)
        except Exception as e:
            print(f"[-] NC Loop Error ({gid}): {e}", flush=True)

def extract_group_info(chat):
    gid = str(chat.get('groupId') or chat.get('id') or chat.get('teamId') or '').strip()
    gname = str(
        chat.get('groupName')
        or chat.get('name')
        or chat.get('title')
        or chat.get('nickName')
        or 'Unknown Group'
    ).strip()
    return gid, gname

def authenticate_headless():
    global saved_login, saved_pass, saved_device, DEVICE_ID, BMG_SIGN

    env_login = os.getenv('BMG_LOGIN', DEFAULT_LOGIN).strip()
    env_pass = os.getenv('BMG_PASS', DEFAULT_PASS).strip()
    env_dev = os.getenv('BMG_DEVICE_ID', '').strip() or None

    login_loaded, pass_loaded, dev_loaded, token_loaded, uid_loaded, ts_loaded, sign_loaded = load_session()

    # Reuse saved session if credentials match and session is < 1 hour old (same as WZRD-TOOL)
    if login_loaded == env_login and pass_loaded == env_pass and token_loaded and uid_loaded:
        if dev_loaded:
            DEVICE_ID = dev_loaded
            ctx.device = dev_loaded
        if sign_loaded:
            BMG_SIGN = sign_loaded
        if ts_loaded and (int(time.time()) - ts_loaded) < 3600:
            ctx.token, ctx.uid = token_loaded, str(uid_loaded)
            test = ctx.req(
                'GET',
                '/friend/api/v2/friends/status',
                {'showBigParty': '1', 'targetId': 224, 'userId': 224},
                auth=True,
            )
            if test != 401 and test is not None and test.get('code') == 1:
                saved_login, saved_pass, saved_device = login_loaded, pass_loaded, dev_loaded
                save_session(saved_login, saved_pass, saved_device, token_loaded, uid_loaded, sign_loaded)
                return True
        cprint(M['session_expired'], Colors.YELLOW)

    t, uid, err = login(env_login, env_pass, env_dev)
    if t is None:
        cprint(M['auth_fail'].format(err), Colors.RED)
        return False

    ctx.token, ctx.uid = t, uid
    saved_login, saved_pass, saved_device = env_login, env_pass, ctx.device
    save_session(saved_login, saved_pass, saved_device, t, uid, BMG_SIGN)
    return True

def main():
    cprint(M['start'] + '\n', Colors.PURPLE)

    if not authenticate_headless():
        sys.exit(1)

    cprint(M['login_ok'], Colors.GREEN)

    try:
        if fetch_engine_versions():
            cprint(M['engines_ok'].format(format_engine_versions()), Colors.BLUE)
        else:
            cprint(M['engines_fail'], Colors.YELLOW)
    except Exception as e:
        cprint(f'{M["engines_fail"]} ({e})', Colors.YELLOW)

    filter_raw = os.getenv('TARGET_GROUP_IDS', '').strip()
    allowed_ids = {x.strip() for x in filter_raw.split(',') if x.strip()} if filter_raw else None

    chats = h_get_groups()
    targets = []
    seen_gids = set()

    for chat in chats:
        gid, gname = extract_group_info(chat)
        if not gid or gid in seen_gids:
            continue
        if allowed_ids is not None and gid not in allowed_ids:
            continue
        seen_gids.add(gid)
        targets.append((gid, gname))

    if not targets:
        cprint(M['no_group'], Colors.YELLOW)
        while True:
            time.sleep(60)

    with NC_LOCK:
        for gid, gname in targets:
            stop_event = threading.Event()
            th = threading.Thread(
                target=nc_worker,
                args=(gid, gname, 'sequence', AUTO_TEXTS, stop_event),
                daemon=True,
            )
            task_id = len(ACTIVE_NC_TASKS) + 1
            ACTIVE_NC_TASKS[task_id] = {'thread': th, 'event': stop_event, 'id': gid, 'name': gname}
            th.start()
            cprint(f"[+] Started NC Task #{task_id} -> Group ID: {gid} | Name: {gname}", Colors.GREEN)

    while True:
        time.sleep(60)

if __name__ == '__main__':
    main()
