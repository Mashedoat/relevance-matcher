# Strategic Relevance Matcher

A skill for your own AI agent. Give it an emerging field in one line, and your company's own lists. It returns a **reading**: which business lines the field could touch, which of your own pages and products back each link, how broad or focused the match is, and what the evidence cannot show.

It is a first-pass screen. It answers "who in the company should look at this?", not "will this work?".

## How it decides

**What decides where a material is used? The property a part needs.**

The agent names the parts of the field and what each must do. Your lists name the products. The agent never names a product from memory.

Eight questions, in order. Some are judgements the model makes; the rest are lookups in your lists, done by a small script.

| | Question | Who decides |
|---|---|---|
| Q1 | What is the input? | model |
| Q2 | What must the material do in each part? | model |
| Q3 | Which business lines could serve it? | model, from your list |
| Q4 | Is each link backed by your own pages? | lookup |
| Q5 | Which properties does it call for? | model, from your tags |
| Q6 | Differentiated or commodity? | lookup |
| Q7 | Broad or focused? | lookup |
| Q8 | What can this evidence not show? | model |

Four rules it keeps:

1. The model chooses from your lists. It never names a product from memory.
2. A link your own pages do not back is kept, in a second band of its own.
3. A broad match is reported as broad, not dressed up as a precise hit.
4. Model-suggested relevance is not technical qualification, and every reading says so.

## Use it

You need an agent that can read files. Running Python is helpful but not required.

**From GitHub.** Give your agent this repository's link and ask it to read `SKILL.md` first, then follow it.

**From a local copy.** Download and unzip the repository. Put the folder where your agent keeps its skills, or simply point the agent at the folder.

Then hand it your own lists and a field:

> Use the strategic-relevance-matcher skill. My lists are in `./my-lists`. The field is "solid-state batteries".

## Your lists

Five CSV files in one folder. `lists-example/` has a complete made-up set to copy from.

| File | What it holds |
|---|---|
| `business_lines.csv` | your business lines |
| `application_pages.csv` | what you say your products are for, and which products |
| `products.csv` | your products, each in a business line and a capability cluster |
| `clusters.csv` | products grouped by what they can do, with property tags |
| `attribute_tags.csv` | the properties, each marked differentiated, commodity or unknown |

The first three are enough for the broad view across all business lines. The last two add the deep view on one line.

Bring lists you are allowed to use. The skill works on whatever you give it and sends nothing anywhere by itself; what your agent does with the files depends on the agent.

## See it run

[`examples/humanoid-robots.md`](examples/humanoid-robots.md) is a full run on the made-up lists, with the script output shown and the finished reading at the end.

## What is in here

```
SKILL.md                      the procedure your agent follows
scripts/lookup.py             the lookups (standard library only)
lists-example/                five CSV files for a made-up company
examples/humanoid-robots.md   a worked reading
```

## Status

Version 0.2. The company and products in the example are made up; any resemblance to a real catalogue is coincidence. The method comes from a working prototype described at [time-return.bid/matcher](https://time-return.bid/matcher/).

MIT licence.
