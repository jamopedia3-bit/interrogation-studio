#!/usr/bin/env python3
"""OWNER-ONLY: license keys banata hai. Ye file student ke paas kaam nahi karti
(private key ~/.iq-studio/owner/private.pem chahiye — wo repo mein nahi jati).

Pehli dafa (owner ke computer par):
    python3 tools/make_key.py --init-owner
    # -> ~/.iq-studio/owner/private.pem + tools/pub.pem (public repo mein jati hai)

Nayi key (ek banda, ek PC):
    python3 tools/make_key.py --name "Ali" --days 365
    -> IQ-.... key print hoti hai; wohi banda ko do.
"""
import base64
import json
import os
import subprocess
import sys
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWNER_DIR = os.path.join(os.path.expanduser('~'), '.iq-studio', 'owner')
PRIV = os.path.join(OWNER_DIR, 'private.pem')
PUB_OUT = os.path.join(ROOT, 'tools', 'pub.pem')


def b64e(b):
    return base64.urlsafe_b64encode(b).decode().rstrip('=')


def init_owner():
    os.makedirs(OWNER_DIR, exist_ok=True)
    os.chmod(OWNER_DIR, 0o700)
    subprocess.run(['openssl', 'genpkey', '-algorithm', 'RSA', '-pkeyopt',
                    'rsa_keygen_bits:2048', '-out', PRIV], check=True,
                   capture_output=True)
    os.chmod(PRIV, 0o600)
    subprocess.run(['openssl', 'rsa', '-pubout', '-in', PRIV, '-out', PUB_OUT],
                   check=True, capture_output=True)
    print(f'✅ Owner key ban gayi: {PRIV}')
    print(f'✅ Public key repo mein: {PUB_OUT}  (ise commit karo)')


def make_key(name, days=365, kid=None, device=None):
    if not os.path.exists(PRIV):
        sys.exit('❌ Owner private key nahi mili. Pehle: python3 tools/make_key.py --init-owner')
    payload = {
        'v': 1,
        'kid': kid or uuid.uuid4().hex[:12],
        'name': name,
        'iat': int(time.time()),
        'exp': int(time.time() + days * 86400) if days > 0 else 0,
        'dev': device,        # None = kisi bhi PC par, warna sirf usi PC par
    }
    p64 = b64e(json.dumps(payload, separators=(',', ':')).encode())
    tmp = os.path.join(OWNER_DIR, '.msg')
    open(tmp, 'wb').write(p64.encode())
    sig = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', PRIV, tmp],
                         check=True, capture_output=True).stdout
    os.remove(tmp)
    key = f'IQ.{p64}.{b64e(sig)}'
    # ledger — har key yahan save hoti hai
    ledger = os.path.join(OWNER_DIR, 'keys.csv')
    new = not os.path.exists(ledger)
    with open(ledger, 'a') as f:
        if new:
            f.write('name,key,kid,issued,expires,device,revoked\n')
        f.write(f'{name},{key},{payload["kid"]},'
                f'{time.strftime("%Y-%m-%d")},'
                f'{time.strftime("%Y-%m-%d", time.localtime(payload["exp"])) if payload["exp"] else "never"},'
                f',no\n')
    print(key)
    print(f'\n# {name} — {days} din', file=sys.stderr)
    return key


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--init-owner' in args:
        init_owner()
        sys.exit(0)
    name, days, device = None, 365, None
    for i, a in enumerate(args):
        if a == '--name':
            name = args[i + 1]
        elif a == '--days':
            days = int(args[i + 1])
        elif a == '--device':
            device = args[i + 1]
    if not name:
        sys.exit(__doc__)
    make_key(name, days, device=device)
