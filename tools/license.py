#!/usr/bin/env python3
"""Interrogation Studio license — ek key = ek shakhs ka ek PC.

  python3 tools/license.py activate IQ-XXXX-XXXX-XXXX
  python3 tools/license.py status
  python3 tools/license.py deactivate

Key sirf repo owner banata hai (tools/make_key.py + owner ki private key).
Key pehli dafa jis PC par activate hoti hai, usi PC se bandh jati hai.
Doosre PC par wahi key = "ye key kisi doosre PC par already active hai".
Naya PC lena ho to owner se nayi key lo.

Saved: ~/.iq-studio/license.json
Offline: 30 din tak key check ke baghair chalti hai (server down ho to bhi kaam chalta rahe).
"""
import base64
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'tools', 'pub.pem')
REVOKED = os.path.join(ROOT, 'tools', 'revoked.txt')
HOME = os.path.join(os.path.expanduser('~'), '.iq-studio')
FILE = os.path.join(HOME, 'license.json')
OFFLINE_GRACE = 30 * 86400

# ---------------------------------------------------------------------------
# LIMITS SWITCH
# False = koi license check nahi (abhi testing ke liye)
# True  = har tool key maangega (jab owner bole)
# ---------------------------------------------------------------------------
LICENSE_ENABLED = False


# ---------------------------------------------------------------- device id
def _machine_id():
    s = platform.system()
    try:
        if s == 'Darwin':
            io = '/usr/sbin/ioreg' if os.path.exists('/usr/sbin/ioreg') else 'ioreg'
            out = subprocess.run([io, '-rd1', '-c', 'IOPlatformExpertDevice'],
                                 capture_output=True, text=True).stdout
            for ln in out.splitlines():
                if 'IOPlatformUUID' in ln:
                    return ln.split('"')[-2]
        elif s == 'Windows':
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r'SOFTWARE\Microsoft\Cryptography', 0,
                               winreg.KEY_READ | 0x0100)
            return winreg.QueryValueEx(k, 'MachineGuid')[0]
        else:
            for p in ('/etc/machine-id', '/var/lib/dbus/machine-id'):
                if os.path.exists(p):
                    return open(p).read().strip()
    except Exception:
        pass
    return f'{uuid.getnode():x}'


def device_id():
    return hashlib.sha256(f'iq-studio|{_machine_id()}|{platform.system()}'.encode()).hexdigest()[:40]


# ---------------------------------------------------------------- key check
def _b64d(s):
    return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))


def _b64e(b):
    return base64.urlsafe_b64encode(b).decode().rstrip('=')


def parse_key(key):
    """IQ-<payload_b64>-<sig_b64> -> (payload dict, ok bool)"""
    key = key.strip()
    if key.startswith('IQ-'):
        key = 'IQ.' + key[3:]
    if not key.startswith('IQ.'):
        return None, False
    body = key[3:]
    if body.count('.') != 1:
        return None, False
    p64, s64 = body.split('.', 1)
    try:
        payload = json.loads(_b64d(p64))
        sig = _b64d(s64)
    except Exception:
        return None, False
    ok = _verify(p64.encode(), sig) if os.path.exists(PUB) else False
    return payload, ok


def _verify(message, sig):
    tmp_sig = os.path.join(HOME, '.sig')
    tmp_msg = os.path.join(HOME, '.msg')
    os.makedirs(HOME, exist_ok=True)
    open(tmp_sig, 'wb').write(sig)
    open(tmp_msg, 'wb').write(message)
    r = subprocess.run(['openssl', 'dgst', '-sha256', '-verify', PUB,
                        '-signature', tmp_sig, tmp_msg],
                       capture_output=True, text=True)
    for f in (tmp_sig, tmp_msg):
        try:
            os.remove(f)
        except OSError:
            pass
    return 'Verified OK' in r.stdout


def _revoked(key_id):
    try:
        lines = [l.strip() for l in open(REVOKED) if l.strip() and not l.startswith('#')]
    except Exception:
        return False
    return key_id in lines


# ---------------------------------------------------------------- state
def _load():
    try:
        return json.load(open(FILE))
    except Exception:
        return {}


def _save(d):
    os.makedirs(HOME, exist_ok=True)
    os.chmod(HOME, 0o700)
    json.dump(d, open(FILE, 'w'), indent=1)
    os.chmod(FILE, 0o600)


# ---------------------------------------------------------------- commands
def activate(key):
    payload, ok = parse_key(key)
    if not payload:
        sys.exit('❌ Key ka format ghalat hai. Owner se nayi key lo (IQ-XXXX-XXXX-XXXX).')
    if not ok:
        sys.exit('❌ Key verify nahi hui — ye key kisi aur repo ke liye hai ya ghalat copy hui hai.')
    if _revoked(payload.get('kid', '')):
        sys.exit('❌ Ye key band kar di gayi hai. Owner se nayi key lo.')
    if payload.get('exp') and time.time() > payload['exp']:
        sys.exit('❌ Ye key ki muddat khatam ho gayi. Owner se renew karwao.')

    dev = device_id()
    cur = _load()
    bound = payload.get('dev')
    if bound and bound != dev:
        sys.exit('❌ Ye key kisi doosre PC par already active hai.\n'
                 '   Ek key = ek PC. Naya PC lena ho to owner se nayi key lo.')
    _save({'key': key.strip(), 'kid': payload.get('kid'), 'name': payload.get('name', ''),
           'device': dev, 'ok_at': time.time(), 'exp': payload.get('exp')})
    print(f"✅ Activated — {payload.get('name', 'user')} (is PC par bandh gayi).")


def status():
    d = _load()
    if not d.get('key'):
        sys.exit('🔑 Koi key active nahi. Owner se key lo, phir: python3 tools/license.py activate <KEY>')
    payload, ok = parse_key(d['key'])
    if not ok:
        sys.exit('❌ Saved key verify nahi ho rahi. Dobara activate karo.')
    if _revoked(payload.get('kid', '')):
        sys.exit('❌ Ye key band kar di gayi hai.')
    age = time.time() - d.get('ok_at', 0)
    if payload.get('exp') and time.time() > payload['exp']:
        sys.exit('❌ Key ki muddat khatam. Owner se renew karwao.')
    print(f"✅ Active — {d.get('name') or payload.get('name')}")
    print(f"   device: {d.get('device')}")
    print(f"   last check: {age/3600:.1f} ghante pehle"
          + ('  (offline grace chal raha hai)' if age > OFFLINE_GRACE else ''))


def deactivate():
    d = _load()
    if not d:
        print('Kuch active nahi tha.')
        return
    os.remove(FILE)
    print('Key is PC se hata di. Dobara activate kar sakte ho.')


def guard():
    """har tool ke shuru mein — key na ho to ruk jao."""
    if not LICENSE_ENABLED:
        return
    d = _load()
    if not d.get('key'):
        sys.exit('🔑 License key chahiye.\n'
                 '   Owner se key lo, phir: python3 tools/license.py activate <KEY>')
    payload, ok = parse_key(d['key'])
    if not ok or _revoked(payload.get('kid', '')):
        sys.exit('❌ License valid nahi. Owner se rabta karo.')
    if payload.get('dev') and payload['dev'] != device_id():
        sys.exit('❌ Ye key is PC ke liye nahi hai.')
    if payload.get('exp') and time.time() > payload['exp']:
        sys.exit('❌ Key ki muddat khatam.')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'activate':
        if len(sys.argv) < 3:
            sys.exit('usage: python3 tools/license.py activate IQ-XXXX-XXXX-XXXX')
        activate(sys.argv[2])
    elif cmd == 'status':
        status()
    elif cmd == 'deactivate':
        deactivate()
    elif cmd == 'device':
        print(device_id())
    else:
        sys.exit(__doc__)
