"""Step 4: your own quality check. Shows the AI's answer for each article, one at a time.
You type o (ok) or w (wrong). Your answers are saved in data/analysed.csv after every article."""

import sys

import pandas as pd

HOW_MANY = 20  # check the first 20 articles

df = pd.read_csv("data/analysed.csv", dtype=str).fillna("")

todo = [i for i in df.index[:HOW_MANY] if df.at[i, "summary"] and not df.at[i, "my_check"]]
if not todo:
    print("Nothing left to check in the first", HOW_MANY, "articles.")
    sys.exit()

print(f"{len(todo)} articles to check. Type  o = ok,  w = wrong,  s = skip,  q = stop and save.\n")

for n, i in enumerate(todo, start=1):
    r = df.loc[i]
    print("=" * 70)
    print(f"Article {i + 1}  ({n} of {len(todo)})")
    print(f"Headline:   {r['title']}")
    print(f"Link:       {r['link']}")
    print("-" * 70)
    print(f"AI summary: {r['summary']}")
    print(f"Technology: {r['technology']}   |   Category: {r['category']}")
    print(f"Maturity:   {r['maturity']}   |   Relevance: {r['relevance']}/5")
    if "competitor" in r:
        print(f"Competitor: {r['competitor']}   |   Confidence: {r['confidence']}")
    print(f"Why:        {r['why_relevant']}")
    print("-" * 70)

    answer = ""
    while answer not in ("o", "w", "s", "q"):
        answer = input("Your check (o / w / s / q): ").strip().lower()
    if answer == "q":
        break
    if answer == "s":
        continue
    df.at[i, "my_check"] = "ok" if answer == "o" else "wrong"
    if answer == "w":
        df.at[i, "my_note"] = input("What was wrong? (a few words): ").strip()
    df.to_csv("data/analysed.csv", index=False)   # save after every answer
    print()

checked = df[df["my_check"] != ""]
wrong = (checked["my_check"] == "wrong").sum()
print(f"\nSaved. Checked so far: {len(checked)}, wrong: {wrong}.")
print("Now run:  python report.py")
