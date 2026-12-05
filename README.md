# AI tech scouting digest

A small Python tool that scans the news on one technology topic, uses an LLM (Google Gemini) to summarise and tag each article, and makes a weekly one-page digest and a technology radar.

My first topic is **lasers in battery and EV production**. The tool judges relevance for TRUMPF (machine tools and industrial lasers), where I worked as an application engineer. Topic, search words and company are settings, so the same tool can scan any other field.

![Technology radar](output/radar.png)

## Why I built it

Technology scouting means watching news, research and start-ups for early signals and asking: what does this mean for my company? I wanted hands-on experience with how AI can do part of this work, and where it fails. I built the tool in December 2026 with the help of an AI coding assistant (Claude), then tested and improved it on real data.

## How it works

1. `collect.py` searches Google News for a list of search words and saves up to 40 recent articles.
2. `analyse.py` sends each headline to Gemini. The AI writes a short summary and adds tags: technology, category, maturity (research, prototype, on the market or not a technology), relevance from 1 to 5, competitor yes or no, and its confidence.
3. `report.py` makes the weekly digest (`output/digest.md`) with the top 5 signals and the radar (`output/radar.png`).
4. `check.py` is a quality check: it shows each AI answer next to the headline, and the reviewer marks it ok or wrong.

## Quality check: version 1 and version 2

I reviewed the AI results on the same set of articles twice. I used a second AI model (Claude) for a first review and made the final call myself on unclear cases, for example where knowing the laser industry mattered.

| | Version 1 | Version 2 |
|---|---|---|
| AI results reviewed | 16 | 15 (one duplicate removed) |
| Wrong results | 4 (25%) | 1 (7%) |
| Articles with no AI answer | 9 of 40 | 0 of 39 |

What was wrong in version 1, and what I changed:

- **Everything looked "on the market".** 27 of 31 answers had this tag, even news about rules, trade data and awards. I added a "Not a technology" option.
- **Random relevance scores.** Trade statistics got 4 out of 5. I gave the AI a fixed scale with a meaning for each number.
- **Invented facts.** The AI claimed something about TRUMPF's own laser technology that was not in the news. The new instructions forbid claims about the company that the headline does not support.
- **Guessing.** For a vague headline, the AI guessed the topic from the magazine's name. It now marks such cases as "low confidence", and they are left out of the digest and radar.
- **A missed competitor.** The AI treated a partnership by Bystronic, a direct TRUMPF competitor, as a general trend. I added a competitor list.
- **Duplicates and failed requests.** The same story from two websites was counted twice, and 9 requests failed because of the free plan's limits. Version 2 removes duplicates, retries failed requests and saves every answer immediately.

In version 2 the AI used "Not a technology" too often: 31 of 39 articles. The main cause was my broad search words, which brought mostly business news. For the final run I switched to technical search words (laser welding, tab welding, busbar welding, electrode cutting), and the number of articles about a real technology went from 8 to 15 of 39.

## Limits

- The AI only sees the headline, not the full article, so it can miss details or misjudge maturity.
- Google News gives a sample of the news, not everything, and the results change from day to day.
- A person still has to check the results. The AI is good at sorting many articles quickly, but industry knowledge is needed to see what really matters, such as a competitor's move.

## How to run it

You need Python 3.10 or newer and a free Gemini API key from [Google AI Studio](https://aistudio.google.com).

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a file called `.env` with one line: `GEMINI_API_KEY=your-key`. Never upload this file.

```
python collect.py
python analyse.py
python report.py
python check.py
```

To scan another topic, change `TOPIC`, `SEARCH_TERMS`, `CATEGORIES` and `COMPANY` in `settings.py`.

## Next steps

- Read the full article text, not only the headline
- Add research papers (arXiv) and patents as sources
- Run it automatically once a week
- Compare two AI models on the same articles

## Files

- `data/analysed_v1_checked.csv` and `data/analysed_v2_checked.csv`: the reviewed results of both versions
- `output/digest.md`: the latest weekly digest
- `v1_code/`: the first version of the code, for comparison
