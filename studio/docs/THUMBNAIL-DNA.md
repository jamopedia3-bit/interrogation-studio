# 🖼️ Thumbnail DNA — competitors ke sab se viral interrogation thumbnails se

Data: 48 sab se viral competitor thumbnails (212K – 15.6M views), har ek DeepSeek vision se parha gaya.
Interview-room wale 36 ka nichod neeche hai (bodycam / outdoor wale chhor diye — hum woh nahi banate).
`thumbnail.py` isi DNA se prompt banata hai. Competitor ki image kabhi copy / upload mat karo — sirf style.

## 1. Criminal kaise dikhta hai
| Cheez | Data |
|---|---|
| Kursi par baitha, interview room mein | **100%** (36/36) |
| Crop | **waist-up 61%** · poora room (wide) 33% · sirf chehra close-up **6%** (lagbhag kabhi nahi) |
| Image upscaled / sharp / color-graded | **92%** — asli CCTV frame ko saaf + bada karo, naya insaan mat banao |
| Jeetne wale expressions | smug / muskurata / hansta **31%** · defensive / blank **33%** · shock / confused **22%** · rota / girgirata **14%** |

Room hamesha dikhe: table, kursi, deewar, CCTV angle. Detective peeche se / side par (aksar).

## 2. Text
| Cheez | Data |
|---|---|
| Lafz | median **2–3** (1–8). 8 se zyada kabhi nahi |
| Size | biggest line = image height ka **~12% (median)**, range 10–20%. **Bahut bada (poori screen) text NAHI** |
| Rang | **safed** (~89%) + black outline / shadow; kabhi 1 lafz laal ya peela |
| Jagah | upar (47%), upar-left / right (28%) — chehre ke upar nahi |
| Qism | **criminal / detective ki asli line (quote) 56%** · label (KILLER, PURE EVIL) 44% |

### Asli viral examples (text)
"Why was I arrested if I'm not under arrest?" · Master Manipulator · You have me on camera? · But I HATE HER. ·
I WOULD NEVER DO SUCH A THING · "THE BODIES A MILE FROM YOUR HOUSE" · it's all on CAMERA? · PURE EVIL ·
My baby my choice. · it's on camera!? · SHE WAS A STUDENT? · "I'm going to prison?" · I Felt NOTHING ·
thinks she's fooling cops · "Her Skin Peeled Off" · i need to go home. · Sorry for looking so rough ·
BLAIR THINKS NO ONE SAW HIM · He was so lazy. I just couldn't take it anymore. · *slips up* · *SHOCKED*

Qaida: quote **transcript mein se asli** ho. Jhooti line kabhi nahi.

## 3. Graphics
| Graphic | Kitne thumbnails |
|---|---|
| REC / AXON camera UI (laal dot, battery, corner brackets, timecode) | **~50%** |
| Laal arrow criminal ki taraf | ~19% |
| Chehre ka chhota inset (mugshot jaisa) | ~8% |
| Kuch nahi | ~19% |
Ek hi bara cue rakho (arrow **ya** REC UI) — dono bhar ke mat thuso.

## 4. Gaali / slang (censored) — HAR thumbnail par (HARD)
**Har thumbnail par ek starred slang line lazmi.** Pehle transcript ki asli gaali (`thumbnail.py` khud dhoondta hai → `slang_lines.txt`).
Transcript mein na ho to case ke hisaab se 2-5 lafz ki slang line banao (neeche ki list se) — jo case mein chal raha hai usi par:
jhoot pakda gaya → "SHE'S F*CKING LYING" · detective ka gussa → "CUT THE B*LLSH*T" · suspect ka inkaar → "I DIDN'T DO SH*T" ·
ghabrahat → "OH SH*T…" · bachcha / qatl → "YOU SICK B*STARD". `thumbnail.py <p> --text "..."`.
Hamesha **star (*)** ke saath (YouTube ad-safe).
Criminal **kursi par baitha chilla raha** ho (moonh khula, aage jhuka, gussa), waist-up, room dikhe.

| Asli lafz | Thumbnail par |
|---|---|
| fuck / fucking / fucked | F*CK · F*CKING · F*CKED |
| motherfucker | MOTHERF*CKER |
| shit / bullshit / bullshitting | SH*T · BULLSH*T · BULLSH*TTING |
| bitch / son of a bitch | B*TCH · SON OF A B*TCH |
| bastard | B*STARD |
| asshole / ass | A**HOLE · A** |
| damn / goddamn | D*MN · GODD*MN |
| hell | H*LL |
| piss / pissed | P*SS · P*SSED |
| dick / dickhead | D*CK · D*CKHEAD |
| cocksucker | C*CKSUCKER |
| crap | CR*P |
| screw you | SCR*W YOU |
| whore / slut | WH*RE · SL*T |
| jackass / dumbass | JACK*SS · DUMB*SS |
| prick | PR*CK |
| douchebag | D*UCHEBAG |
| scumbag | SC*MBAG |
| shut the fuck up | SHUT THE F*CK UP |
| what the fuck | WHAT THE F*CK |
| go to hell | GO TO H*LL |
| piece of shit | PIECE OF SH*T |
| fuck you / fuck off | F*CK YOU · F*CK OFF |
Bina gaali ke strong lafz: LIAR · PSYCHO · MONSTER · KILLER · PURE EVIL · "I DIDN'T DO IT" · "AM I UNDER ARREST?"

**Kabhi nahi:** nasli / mazhabi / jinsi-rujhan wali gaaliyan (slurs) — strike + demonetize. Bina star ke gaali. Jhooti quote.

## 5. Frame + skin (HARD)
- Default **REC camera frame**: chhota laal REC dot, battery, patli safed corner brackets, timecode, "CAM 01" — jaise asli CCTV.
  **Side par rangeen border / laal glow nahi.** (`--style clean` = sirf laal arrow)
- Saaf aur sharp, lekin **natural skin** — pores, jhurriyan, halki CCTV grain. Plastic / airbrushed / glossy AI skin nahi.

## 6. Mat karo
- Bodycam / outdoor / gari wala layout (hamara niche sirf room hai)
- Poori screen bhar dene wala giant text (12% height kaafi hai)
- Sirf chehre ka close-up jismein room na dikhe
- Naya / nakli chehra — hamesha asli frame ka insaan
- Naam, shehar, khoon, hathiyar
