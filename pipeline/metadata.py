"""Batch 5 metadata — story-driven titles (competitor style), narrative description.

Koi generic "X Thinks ..." template nahi. Har video ke liye:
  - 6 title ideas (hook + setup), best pick
  - narrative description (kya hota hai video mein)
  - thumbnail dialogue concepts (text user khud lagayega — image par text nahi)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


FEMALE_ROLES = {"Wife", "Mother", "Girlfriend", "Ex-Wife", "Daughter", "Sister", "Nurse", "Teacher"}
MALE_ROLES = {"Husband", "Father", "Son", "Brother", "Boyfriend", "Officer", "Deputy", "Detective",
              "Sheriff", "Police Chief", "Pastor", "Cop"}


def gender_of(role, src):
    if role in FEMALE_ROLES:
        return "she"
    if role in MALE_ROLES:
        return "he"
    low = src.lower()
    return "she" if any(k in low for k in ("wife", "mother", "she ", "girlfriend")) else "he"


def who(src):
    low = src.lower()
    table = [("police chief", "Police Chief"), ("chief", "Police Chief"), ("sheriff", "Sheriff"),
             ("deputy", "Deputy"), ("detective", "Detective"), ("officer", "Officer"), ("cop", "Officer"),
             ("wife", "Wife"), ("husband", "Husband"), ("mother", "Mother"), ("mom", "Mother"),
             ("girlfriend", "Girlfriend"), ("boyfriend", "Boyfriend"), ("ex-wife", "Ex-Wife"),
             ("father", "Father"), ("dad", "Father"), ("son", "Son"), ("daughter", "Daughter"),
             ("teacher", "Teacher"), ("nurse", "Nurse"), ("pastor", "Pastor"), ("neighbor", "Neighbor")]
    for k, v in table:
        if k in low:
            return v
    return "Suspect"


def crime_of(src):
    low = src.lower()
    for k, v in [("murder-for-hire", "murder-for-hire"), ("murder", "murder"), ("kill", "murder"),
                 ("stab", "stabbing"), ("shoot", "shooting"), ("arson", "arson"),
                 ("kidnap", "kidnapping"), ("robber", "robbery"), ("bank", "bank robbery")]:
        if k in low:
            return v
    return "murder"


ADJ = {"Wife": ["Cold-Blooded", "Calculating", "Remorseless", "Jealous"],
       "Husband": ["Cold-Blooded", "Calculating", "Remorseless", "Controlling"],
       "Mother": ["Remorseless", "Unthinkable", "Cold-Blooded"],
       "Officer": ["Crooked", "Corrupt", "Arrogant", "Rogue"],
       "Deputy": ["Crooked", "Arrogant", "Rogue"],
       "Detective": ["Corrupt", "Arrogant", "Crooked"],
       "Sheriff": ["Untouchable", "Arrogant", "Corrupt"],
       "Police Chief": ["Untouchable", "Corrupt", "Arrogant"],
       "Girlfriend": ["Jealous", "Calculating", "Cold-Blooded"],
       "Boyfriend": ["Jealous", "Controlling", "Cold-Blooded"],
       "Suspect": ["Cold-Blooded", "Calculating", "Remorseless"]}


def build(vid, src_title, plan, ndx=0):
    """ndx = video index (variety ke liye)."""
    role = who(src_title)
    g = gender_of(role, src_title)
    if role == "Suspect":
        S, O, P, Ocap, Pcap = "They", "them", "their", "Them", "Their"
    else:
        S = "She" if g == "she" else "He"           # subject
        O = "her" if g == "she" else "him"      # object
        P = "her" if g == "she" else "his"      # possessive
        R = "herself" if g == "she" else "himself"
        Ocap = "Her" if g == "she" else "Him"
        Pcap = "Her" if g == "she" else "His"
    crime = crime_of(src_title)
    adj = ADJ.get(role, ADJ["Suspect"])[ndx % len(ADJ.get(role, ADJ["Suspect"]))]

    pool = [
        f"{S} Thought {S} Could Lie {Pcap} Way Out of It — Until Detectives Played the Recording",
        f"{adj} {role} Sat Down to Explain Everything — And Walked Out in Handcuffs",
        f"They Let {Ocap} Talk for an Hour, Then Showed {Ocap} the Evidence That Ended the Interview",
        f"{S} Swore They Never Touched Anyone — Until the Autopsy Report Landed on the Table",
        f"The Moment the {role} Realized the Detectives Already Knew Everything",
        f"{S} Blamed Everyone Else in the Room — And That Is Exactly How They Caught {O}",
        f"Detectives Gave {O} One Last Chance to Tell the Truth — {S} Doubled Down Instead",
        f"{S} Walked Into the Interview Room Smiling — Two Hours Later {S} Was Crying",
        f"The {role} Who Thought Tears Would Save {O} — Until They Played the 911 Call",
        f"Every Lie {S} Told Collapsed the Moment Detectives Opened the Folder",
        f"{S} Kept Asking to Go Home — Then They Told {O} What They Found in the Trunk",
        f"The Most Chilling {role} Interrogation You Will See This Year",
    ]
    titles = [pool[(ndx + i) % len(pool)] for i in range(6)]
    best = titles[0]

    dialogues = ["\"I DID NOTHING!\"", "\"YOU CAN'T PROVE IT!\"", "\"I'M NOT A LIAR!\"",
                 "\"THAT'S NOT WHAT HAPPENED!\"", "\"I WANT MY LAWYER!\"", "\"YOU'RE MAKING A MISTAKE!\""]

    dur = int(plan.get("final_dur") or plan.get("total") or 0)
    mins = max(1, dur // 60)
    desc = (
        f"{S} walked into the interview room believing the story would hold.\n\n"
        f"This is the full, unedited police interrogation in a {crime} case — every question, every pause, "
        f"every time the story changed. No narration, no music, no cuts.\n\n"
        f"Watch how detectives work through the lies, the contradictions and the silences — and how "
        f"one detail brings the whole thing down.\n\n"
        f"Runtime: {mins} minutes\n\n"
        "Chapters:\n"
        "0:00 - The room\n"
        "1:30 - The first questions\n"
        f"{max(2, mins // 3)}:00 - The story changes\n"
        f"{max(3, mins - 8)}:00 - The final admission\n\n"
        f"Source: https://youtu.be/{vid}\n\n"
        "Real interview-room footage, presented for educational purposes."
    )
    tags = ("true crime, police interrogation, interrogation room, full interrogation, confession, "
            "detective interview, no commentary, raw footage, criminal psychology, true crime documentary")

    md = (f"# {best}\n\n"
          f"## Title Ideas (6)\n\n" +
          "\n".join(f"{i}. {t}" for i, t in enumerate(titles, 1)) +
          f"\n\n**Best pick:** {best}\n\n"
          f"## Thumbnail Dialogue (text tum khud lagaoge — image par text nahi)\n\n" +
          "\n".join(f"- {d}" for d in dialogues) +
          f"\n\n## Description\n{desc}\n\n## Tags\n{tags}\n\n"
          f"## Production\n- role: {role}\n- crime: {crime}\n- runtime: {mins} min\n")
    return best, md


if __name__ == "__main__":
    vid, src_title, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    plan = {}
    pf = os.path.join(outdir, "plan.json")
    if os.path.exists(pf):
        plan = json.load(open(pf))
    idx = int(os.environ.get("IDX", "0"))
    best, md = build(vid, src_title, plan, idx)
    open(os.path.join(outdir, "metadata.md"), "w").write(md)
    json.dump({"best": best}, open(os.path.join(outdir, "title.json"), "w"), indent=1)
    print(best)
