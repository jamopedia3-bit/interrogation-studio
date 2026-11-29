# LICENSE — us bande ko kya dikhega (aasan lafzon mein)

## License OFF (abhi yehi hai)
Kuch nahi poochta. Koi bhi clone karke chala sakta hai.

## License ON — 3 tarah ke keys

### A) Simple key (PC lock nahi)
Owner banata hai:
```bash
python3 tools/make_key.py --name "Ali" --days 365
```
Banda kya dekhega:
```bash
$ python3 studio/tools/menu.py
🔑 License key chahiye.
   Owner se key lo, phir: python3 tools/license.py activate <KEY>
```
Key daale:
```bash
$ python3 tools/license.py activate "IQ.eyJ2IjoxLC..."
✅ Activated — Ali (is PC par bandh gayi).
$ python3 studio/tools/menu.py
(menu khul jayega)
```
⚠️ Ye key **kisi bhi PC** par chal sakti hai (agar banda share kar de to).

### B) Device-locked key (ek PC only)
Banda pehle apna device id bhejta hai:
```bash
$ python3 tools/license.py device
c25d4e8a5d10c0a037dcaeb99342ff0d74d5e3d5
```
Owner us id se key banata hai:
```bash
python3 tools/make_key.py --name "Ali" --days 365 --device c25d4e8a5d10c0a037dcaeb99342ff0d74d5e3d5
```
Ab wahi key doosre PC par:
```
❌ Ye key kisi doosre PC par already active hai.
   Ek key = ek PC. Naya PC lena ho to owner se nayi key lo.
```

### C) Server key (Cloudflare)
`tools/license-server/worker.js` deploy karo → activation count, door se revoke.

## Kaunse messages aate hain
| Halat | Message |
|---|---|
| Key nahi | 🔑 License key chahiye. |
| Galat format | ❌ Key ka format ghalat hai. |
| Tampered | ❌ Key verify nahi hui |
| Doosra PC | ❌ Ye key kisi doosre PC par already active hai. |
| Expired | ❌ Ye key ki muddat khatam ho gayi. |
| Revoked | ❌ Ye band kar di gayi hai. |
| Sahi | ✅ Activated — <name> (is PC par bandh gayi). |

## Email? — zaroorat nahi
Key ke andar **naam** aata hai (`--name "Ali"`), email nahi.
Email chahiye ho to `--name "Ali (ali@gmail.com)"` likh do — bas record ke liye.

## Tumhare liye recommendation
| Chahiye | Kya karo |
|---|---|
| Sab log chala sakein | license OFF + public repo |
| Sirf jise do wahi chala sake | license ON + **device-locked key (B)** |
| Repo public rakhna hai | license ON (B) — code dikhega par chala nahi payenge bina key |
| Door se band karna hai | server (C) + revoked.txt |
