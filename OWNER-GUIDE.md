# OWNER GUIDE — keys banana, save karna, share karna

## 1. Pehli dafa (sirf ek baar, tumhare computer par)
```bash
python3 tools/make_key.py --init-owner
```
Isse banti hai:
- `~/.iq-studio/owner/private.pem`  ← **secret, kabhi share nahi**
- `tools/pub.pem`                   ← repo mein jati hai (verify ke liye)

⚠️ **Backup zaroori:** `private.pem` kho gayi to purani keys dobara nahi ban sakti.
Backup: `cp ~/.iq-studio/owner/private.pem ~/Desktop/iq-owner-private.pem`
(usb / encrypted drive / Google Drive private folder)

## 2. Kisi bande ke liye key
```bash
python3 tools/make_key.py --name "Ali" --days 365
```
Output: `IQ.eyJ2IjoxLCJraWQiOi....` — ye poora string us bande ko do (WhatsApp/email).

Uska setup:
```bash
git clone <repo> interrogation-studio
cd interrogation-studio
python3 tools/license.py activate "IQ.eyJ2IjoxLCJraWQiOi...."
python3 studio/tools/menu.py
```

## 3. Key save rakhna (ledger)
Har key `~/.iq-studio/owner/keys.csv` mein automatic save hoti hai:
```
name,key,kid,issued,expires,device,revoked
Ali,IQ.eyJ...,930fa6d0b19...,2026-11-29,2027-11-29,,no
```

## 4. Key band karna
```bash
# uska kid ledger se lo, phir:
echo "<kid>" >> tools/revoked.txt
git add tools/revoked.txt && git commit -m "revoke <name>" && git push
```
Us bande ke computer par next check par key band ho jayegi.

## 5. Doosra PC
Wahi key doosre PC par kaam nahi karegi. Uske liye **nayi key** banao
(purani revoke kar do).

## 6. Server (optional)
`tools/license-server/worker.js` Cloudflare par deploy karo — tab
activation counts aur door se revoke bhi kar sakte ho. Bina server bhi sab chalta hai.
