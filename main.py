import sys, subprocess, os
def auto_install(pkgs):
    for p in pkgs:
        try:
            __import__(p)
        except ImportError:
            pip_name = {'Crypto': 'pycryptodome'}.get(p, p)
            print(f'[AMANE] Installing {pip_name}...', flush=True)
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', pip_name])
auto_install(['requests','urllib3','Crypto'])

import json, random, time, requests, base64, re, urllib3, hashlib, platform, getpass, pathlib, threading
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5, AES
from Crypto.Random import get_random_bytes

class Colors:
    END='\033[0m'
    RED='\033[91m'
    GREEN='\033[92m'
    YELLOW='\033[93m'
    BLUE='\033[94m'
    CYAN='\033[96m'
    PURPLE='\033[95m'
    BOLD='\033[1m'

def cprint(text, color=Colors.CYAN, end='\n'):
    print(f'{color}{Colors.BOLD}{text}{Colors.END}', end=end, flush=True)

M = {
    'start':'========================================\n           AMANE AUTH SYSTEM            \n========================================',
    'login_prompt':'ID/USERNAME: ',
    'pass_prompt':'PASSWORD: ',
    'device_prompt':'DEVICE ID: ',
    'login_ok':'[+] Login OK. Welcome, Amane.',
    'session_prompt':'Press Enter to login with saved session, or 1 to enter new credentials.',
    'session_expired':'Session expired or invalid. Please enter credentials.',
    'session_display':'ID/USERNAME: {}\nPASSWORD: {}\n{}',
    'session_invalid_choice':'Invalid choice. Press Enter to login with saved session or 1 for new credentials.',
    'auth_fail':'Auth Failed: {}',
    'conn_err':'Connection error: {}',
    'engines_ok':'Engine Versions: {}',
    'engines_fail':'Failed to get Current Engine Versions.',
    'no_group':'[-] You are not currently in any groups.',
    'group_title':'=== AMANE GROUPS DASHBOARD ===',
    'profile_title':'=== AMANE USER PROFILE ===',
    'help_title':'=== AMANE COMMAND CENTER ===',
    'help_commands': [
        ("/group", "View your groups dashboard"),
        ("/nc", "Start high-speed background group name changer"),
        ("/killnc", "Stop active group name changer loops"),
        ("/profile", "Display your account statistics and details"),
        ("/help", "Show this help message with all available commands"),
        ("/exit", "Exit the Amane application securely")
    ]
}

PUB_KEY_PEM=(b"-----BEGIN PUBLIC KEY-----\nMIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCLzlsA+3wXCAph80r/xs1bWhVrsJSOQmSBTA0GaBpVIzXqFBaibDmYA3WJDM9rcQ7KpYSyrJ02iFlsN43RnizrHfS+xPtdwuxBQ2Clow5cYPZucqQYL9HIlbBLoighH2eGQqGlVadL7r384iKTz9mmckSUa8hhJzS+WwUAqVO3DwIDAQAB\n-----END PUBLIC KEY-----")
KEY_PAIRS=[("6aDtpIdzQdgGwrpP6HzuPA","9EuDKGtoWAOWoQH1cRng-d5ihNN60hkGLaRiaZTk-6s"),("h0jCHbhVd9Fpkx-FGkxeRw","lOTB7DNdMMpdyUO-psJ5b2ivYGmU5RAy6j6bkpoMYcs"),("dM9XM3sxjfVI6AC77GS9rw","6aNQVhd8pP-Gg7_xM2PTEp92G-77tzHGnPKrwslxmAg")]
DEVICE_ID="E0-8F-4C-8D-E2-1C"
BMG_SIGN="xEGRkZHZJbCH+27N+LBJxktf57OrioeTvwcAUumrFhQ="
ENGINE_VERSIONS={}; APK_URL=None; _engine_fetched=False
SESSION_FILE='session.amane'

DEFAULT_LOGIN = "SukunaPortal"
DEFAULT_PASS = "SukunaHu77"
TARGET_GROUP_ID = "33264312415879277"

def _build_badboy_roasts(count=1000):
    base_roasts = [
        "Badboy L", "FakeBadboy", "SoftBoy", "CryBadboy", "SadBadboy",
        "WeakBadboy", "L Badboy", "MidBadboy", "CloutL", "BotBadboy",
        "ClownBoy", "JokeBadboy", "NoSkillBoy", "L Bozo", "CookedBoy",
        "WashBadboy", "FlopBoy", "BumBadboy", "TrashBoy", "FraudBoy",
        "ChokeBoy", "FrailBoy", "SaltBadboy", "MadBadboy", "TiltBoy",
        "copiumBoy", "L Ratio", "SkipBoy", "MuteBadboy", "BenchBoy",
        "0 IQ Boy", "BrainL", "DumbBadboy", "SlowBoy", "LagBadboy",
        "PingL", "Dc Badboy", "AFK Boy", "GhostBoy", "FoldedBoy",
        "SnappedBoy", "DustBoy", "AshBadboy", "VoidBoy", "ZeroBoy",
        "LostBoy", "MissedBoy", "BrickBoy", "FumbleBoy", "DropBoy",
        "SlopBoy", "CringeBoy", "PoutBoy", "WhineBoy", "BawlBoy",
        "SniffleBoy", "SobBadboy", "L Clown", "L Fraud", "L Bot",
        "L Kid", "L Loser", "L Scrub", "L Rookie", "L Clout",
        "Soft L", "Fake L", "Mid L", "Bum L", "Weak L",
        "Badboy 0/1", "Badboy LLL", "Badboy RIP", "Badboy Out", "Badboy Done",
        "ByeBadboy", "CyaBadboy", "DropBadboy", "MuteBoy", "SkipBadboy",
        "CookBadboy", "RoastBoy", "BurnBoy", "MeltBoy", "ToastBoy",
        "CrumbBoy", "PeasantBoy", "GruntBoy", "PunyBoy", "TinyBoy",
        "ShyBadboy", "ScaredBoy", "ShookBoy", "PanicBoy", "SweatL",
        "TryhardL", "Clueless", "Hopeless", "NoChance", "TooEasy"
    ]
    tags = [
        " L", "L", "?", "!", "x", "0", "z", "v2", "v3", "lol",
        "lmao", "bruh", "nah", "mid", "rip", "f", "k", "p", "w", "zz"
    ]
    out = []
    seen = set()
    for r in base_roasts:
        s = r.strip()
        if 1 <= len(s) <= 10 and s not in seen:
            seen.add(s)
            out.append(s)
            if len(out) == count:
                return out

    rng = random.Random(20261209)
    while len(out) < count:
        stem = rng.choice(base_roasts).strip()
        suffix = rng.choice(tags)
        cand = f"{stem}{suffix}" if suffix.startswith(" ") else f"{stem}{suffix}"
        if len(cand) > 10:
            cand = (stem[:10 - len(suffix)] + suffix).strip()
        if 1 <= len(cand) <= 10 and cand not in seen:
            seen.add(cand)
            out.append(cand)
    return out

AUTO_TEXTS = _build_badboy_roasts(1000)

ACTIVE_NC_TASKS = {}
NC_LOCK = threading.Lock()

def to_json(o): return json.dumps(o, separators=(',',':'))
def md5(d): return hashlib.md5(d.encode()).hexdigest()
def rand_hex(l): return ''.join(random.choices('0123456789abcdef', k=l))
def enc_pass(p):
    key = RSA.import_key(PUB_KEY_PEM); cipher = PKCS1_v1_5.new(key); encrypted = cipher.encrypt(p.encode())
    return base64.b64encode(encrypted).decode()
def pick_keys(): return random.choice(KEY_PAIRS)

def _session_key():
    try: user = getpass.getuser()
    except Exception: user = ''
    base = (platform.node() + user + 'AMANE_SESSION_SALT_v1').encode('utf-8', 'ignore')
    return hashlib.sha256(base).digest()[:32]

def _encrypt_session(payload: bytes) -> str:
    key = _session_key(); nonce = get_random_bytes(12)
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
        r = requests.get('https://pastebin.com/raw/yYnpiH51', headers={'User-Agent':'amane.core','Host':'pastebin.com'}, timeout=10)
        if r.status_code != 200: return []
        return re.findall(r'{"device":\s*"([^"]+)",\s*"signature":\s*"([^"]+)"}', r.text)
    except requests.RequestException:
        return []

def pick_random_device():
    devices = fetch_device_list()
    if not devices: return None, None
    return random.choice(devices)

def _sign(path, params=None, body=None, device=None, ak=None, sk=None):
    params = params or {}; body = body or ''
    if ak is None or sk is None: ak, sk = pick_keys()
    n = rand_hex(32); t = str(int(time.time()))
    ps = '&'.join(f'{k}={params[k]}' for k in sorted(params))
    base = ak + path + n + t + ps + body + sk
    first = md5(base)
    return n, t, (md5(first + device) if device else first)

class Ctx:
    def __init__(self):
        self.s = requests.Session()
        self.token = None; self.uid = None; self.device = DEVICE_ID; self.sign = BMG_SIGN
    
    def req(self, method, path, params=None, body=None, auth=True):
        params = params or {}; bs = to_json(body) if body else None
        if auth:
            if method == 'POST' and path == '/user/api/v4/account/login': device = None
            else: device = self.device
        else: device = None
        ak, sk = pick_keys(); n, t, s = _sign(path, params, bs or '', device, ak, sk)
        hdrs = {
            'Host':'gw.sandboxol.com', 'os':'android', 'userdeviceid':self.device,
            'x-apikey':ak, 'x-nonce':n, 'x-time':t, 'x-sign':s, 'x-urlpath':path, 'user-agent':'okhttp/4.12.0'
        }
        if auth:
            hdrs.update({
                'userid':str(self.uid) if self.uid else '', 'access-token':str(self.token) if self.token else '',
                'manufacturer':'WZRD_2412DPC0AG', 'package_name_en':'com.sandboxol.blockymods', 'brand':'WZRD', 'model':'WZRD_2412DPC0AG', 'devicemodel':'WZRD_2412DPC0AG'
            })
        if bs: hdrs['content-type'] = 'application/json; charset=UTF-8'
        q = '&'.join(f'{k}={v}' for k, v in sorted(params.items()))
        url = f'https://gw.sandboxol.com{path}{f"?{q}" if q else ""}'
        try:
            r = self.s.request(method, url, headers=hdrs, data=bs, timeout=10)
        except requests.RequestException:
            return None
        if r.status_code == 401: return 401
        if r.status_code != 200: return None
        try: return r.json()
        except ValueError: return None

ctx = Ctx()

def login(login_str, password, device_id=None):
    global DEVICE_ID, BMG_SIGN
    if password.startswith('eyJ'):
        if not login_str.isdigit(): return None, None, 'Token login numeric error'
        if not device_id: return None, None, 'Device ID required'
        old_t, old_u, old_d = ctx.token, ctx.uid, ctx.device; old_sign = BMG_SIGN
        ctx.token, ctx.uid, ctx.device = password, login_str, device_id
        test = ctx.req('GET', '/friend/api/v2/friends/status', {'showBigParty':'1','targetId':224,'userId':224}, auth=True)
        if test == 401 or test is None or test.get('code') != 1:
            ctx.token, ctx.uid, ctx.device = old_t, old_u, old_d; BMG_SIGN = old_sign
            return None, None, 'Invalid token or device ID'
        return password, login_str, None
    else:
        if len(password) > 16: return None, None, 'Password too long'
        dev, sgn = pick_random_device()
        if dev is None: dev = DEVICE_ID; sgn = BMG_SIGN
        ctx.device = dev; DEVICE_ID = dev; BMG_SIGN = sgn
        ak, sk = pick_keys(); p = enc_pass(password)
        body = to_json({'account':login_str, 'password':p, 'tsvAccount':'', 'tsvPlatform':'', 'tsvToken':''})
        n, t, s = _sign('/user/api/v4/account/login', body=body, device=None, ak=ak, sk=sk)
        hdrs = {
            'Host':'gw.sandboxol.com', 'bmg-device-id':ctx.device, 'bmg-sign':BMG_SIGN, 'os':'android',
            'apptype':'WZRD-TOOL', 'x-apikey':ak, 'x-nonce':n, 'x-time':t, 'x-sign':s,
            'manufacturer':'WZRD_2412DPC0AG', 'package_name_en':'com.sandboxol.blockymods', 'brand':'WZRD', 'model':'WZRD_2412DPC0AG', 'devicemodel':'WZRD_2412DPC0AG',
            'x-urlpath':'/user/api/v4/account/login', 'content-type':'application/json; charset=UTF-8', 'user-agent':'okhttp/4.12.0'
        }
        try:
            r = requests.post('https://gw.sandboxol.com/user/api/v4/account/login', headers=hdrs, data=body, timeout=15)
        except requests.RequestException as e:
            return None, None, str(e)
        if r.status_code != 200: return None, None, f'HTTP {r.status_code}'
        try: d = r.json()
        except ValueError: return None, None, 'Invalid JSON'
        if d.get('code') != 1: return None, None, f'Auth: {d.get("message")}'
        tok = d['data'].get('accessToken')
        if tok is None: return None, None, '2FA Active'
        return tok, str(d['data']['userId']), None

def save_session(login_str, password, device, token, uid, sign):
    data = {'login':login_str, 'password':password, 'device':device, 'token':token, 'uid':uid, 'timestamp':int(time.time()), 'sign':sign}
    try: blob = _encrypt_session(json.dumps(data).encode('utf-8'))
    except Exception: return
    for path in (SESSION_FILE, str(pathlib.Path(os.path.expanduser('~')) / SESSION_FILE)):
        try:
            with open(path, 'w') as f: f.write(blob)
            break
        except OSError: continue

def fetch_engine_versions():
    global ENGINE_VERSIONS, APK_URL, _engine_fetched
    if _engine_fetched: return True
    try:
        resp = ctx.req('GET', '/config/files/blockymods-official-check-version', auth=False)
        if not resp or resp.get('code') != 1: return False
        apk_url = resp.get('data', {}).get('apkUrl')
        if not apk_url: return False
        APK_URL = apk_url
        matches = re.findall(r'engine(\d+)-(\d+)', apk_url)
        if not matches: return False
        for eng_num, ver in matches: ENGINE_VERSIONS[eng_num] = ver
        _engine_fetched = True; return True
    except Exception:
        return False

def h_get_groups():
    params = {'pageNo': 0, 'pageSize': 50}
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
        'inviterId': int(ctx.uid) if ctx.uid and ctx.uid.isdigit() else 0
    }
    r = ctx.req('PUT', '/msg/api/v1/msg/group/chat/modify', body=body)
    if r and r.get('code') == 1:
        return True
    return False

def nc_worker(gid, gname, mode, texts, stop_event):
    pool = list(texts)
    while not stop_event.is_set():
        try:
            random.shuffle(pool)
            for t in pool:
                if stop_event.is_set(): break
                chosen = random.choice(pool)
                success = h_rename_group(gid, chosen)
                if success:
                    print(f"[+] [NC] Successfully renamed group {gid} ({gname}) -> {chosen}", flush=True)
                else:
                    print(f"[-] [NC] Failed to rename group {gid} -> Server rejected update.", flush=True)
        except Exception as e:
            print(f"[-] NC Loop Error: {e}", flush=True)

def main():
    global ctx, DEVICE_ID, BMG_SIGN
    cprint(M['start'] + '\n', Colors.PURPLE)

    login_str = os.getenv('BMG_LOGIN', DEFAULT_LOGIN).strip()
    password = os.getenv('BMG_PASS', DEFAULT_PASS).strip()
    device_id = os.getenv('BMG_DEVICE_ID', '').strip() or None
    target_gid = os.getenv('TARGET_GROUP_ID', TARGET_GROUP_ID).strip()

    t, uid, err = login(login_str, password, device_id)
    if t is None:
        cprint(M['auth_fail'].format(err), Colors.RED)
        sys.exit(1)

    ctx.token, ctx.uid = t, uid
    save_session(login_str, password, ctx.device, t, uid, BMG_SIGN)
    cprint(M['login_ok'], Colors.GREEN)

    try:
        if fetch_engine_versions():
            cprint(M['engines_ok'].format(", ".join([f"v{k}-{v}" for k, v in ENGINE_VERSIONS.items()])), Colors.BLUE)
        else:
            cprint(M['engines_fail'], Colors.YELLOW)
    except Exception:
        pass

    gname = "Target Group"
    for chat in h_get_groups():
        gid = str(chat.get('groupId') or chat.get('id') or chat.get('teamId') or '')
        if gid == target_gid:
            gname = chat.get('groupName') or chat.get('name') or chat.get('title') or chat.get('nickName') or 'Target Group'
            break

    with NC_LOCK:
        stop_event = threading.Event()
        th = threading.Thread(target=nc_worker, args=(target_gid, gname, 'sequence', AUTO_TEXTS, stop_event), daemon=True)
        ACTIVE_NC_TASKS[1] = {'thread': th, 'event': stop_event, 'id': target_gid, 'name': gname}
        th.start()
        cprint(f"[+] Started high-speed background NC on Task #1 -> Group ID: {target_gid} | Name: {gname}", Colors.GREEN)

    while True:
        time.sleep(60)

if __name__ == '__main__':
    main()
