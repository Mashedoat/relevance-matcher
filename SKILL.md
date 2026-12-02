---
name: strategic-relevance-matcher
description: First-pass screen of whether an emerging field, technology, part, material or start-up connects to a company's product portfolio, and where. Works only from the company's own lists (business lines, application pages, products, capability clusters, property tags) and states what the evidence cannot show. Use when someone asks "does X matter to us?", "which business line should look at this?", or wants a relevance reading for a new field or company. Not a technical qualification.
---

# Strategic relevance matcher

One line comes in, for example "humanoid robots". A **reading** goes out: which business lines the field could touch, backed by which of the company's own pages and products, how broad or focused the match is, and what this evidence cannot show.

The method rests on one idea: **what decides where a material is used is the property a part needs.** So you name the parts and what each must do, and the company's own lists name the products. You never name a product from memory.

## What you need before you start

Five lists from the user, as CSV files in one folder. `lists-example/` shows the format with a made-up company.

| File | Columns | Needed for |
|---|---|---|
| `business_lines.csv` | `id, name, sells` | both views |
| `application_pages.csv` | `id, title, business_line, products` (product ids separated by `;`) | broad view |
| `products.csv` | `id, name, business_line, cluster` | both views |
| `clusters.csv` | `id, name, business_line, tags` (tag ids separated by `;`) | deep view |
| `attribute_tags.csv` | `id, name, scarcity` (`differentiated`, `commodity` or `unknown`) | deep view |

Run `python scripts/lookup.py --lists <folder> check` first. It validates the files and tells you which views they support.

If the lists are missing, ask for them and stop. Do not build a catalogue from what you remember about the company: the whole value of the reading is that every product in it can be traced to the company's own list. If only the first three files exist, do the broad view and say the deep view was not possible.

## Who decides what

Each step is either a **judgement** (you decide, and say why) or a **lookup** (the lists decide; use `scripts/lookup.py`, or read the files directly if you cannot run code). Keep them apart. When a lookup returns nothing, that is the answer.

## The eight questions

**Q1. What is the input?** *(judgement)*
Read the one line as a field, a part, a company or a material. If it could be read another way, list the other readings and say which one you are following. Do not silently pick.

**Q2. What must the material do in each part?** *(judgement)*
Break the input into 3 to 5 parts or process steps. For each, write the requirement as a property a material must have, in plain words. This list drives everything after it, so keep it short and concrete. Number the parts.

### Broad view: all business lines

**Q3. Which business lines could serve it?** *(judgement, from the list)*
For each part, name the business lines from `business_lines.csv` that could plausibly serve it, and the line's role. Write the role from the line's side, so it cannot be read backwards:

- **supplier to the field**: the field's players would buy from the line
- **customer of the field**: the line would buy from them
- **competitor**: they sell against the line
- **target**: they are someone the line might partner with or acquire

Then pick application pages from `application_pages.csv` whose titles fit the part's requirement. Pick by id. You may pick none.

Then look up what those pages carry *(lookup)*:

```
python scripts/lookup.py --lists <folder> pages AP01 AP05 ...
```

**Q4. Is each link backed by the company's own pages?** *(lookup)*
A link is one business line serving one part.
- **Band 1**: at least one picked page from that line fits the part. Cite the page and its products.
- **Band 2**: you believe the line could serve the part, but no page in the list supports it. Keep the link, mark it unbacked, and give your reason in one sentence.

A page fits when its title names the part's use or one of the properties the part needs. One property out of several is enough for Band 1, but then say which property the page covers and which it leaves open. A fit is not a qualification: a page on silicone rubber reinforcement backs "reinforces rubber", not "works in a coolant hose".

Band 2 is not a failure. It is where the catalogue and your judgement disagree, which is often the most interesting line of the reading. Never delete it, and never promote it.

### Deep view: one business line

Do this for the line with the most Band 1 links, or the line the user names.

**Q5. Which properties does the input call for?** *(judgement, from the list)*
Translate the Q2 requirements into tag ids from `attribute_tags.csv`. Only ids that exist. If a requirement has no tag, say so and do not stretch a nearby tag to cover it; that gap is information, and the requirement was simply not checked.

Tags belong to clusters, not to single products. Write "C1 carries T01 and T03 and contains P101, P102". Do not say which product has which property; the lists do not tell you.

Then look up which capability clusters carry those tags *(lookup)*:

```
python scripts/lookup.py --lists <folder> clusters --line BL1 T01 T03 ...
```

**Q6. Differentiated or commodity?** *(lookup)*
Read the `scarcity` column for each matched tag. Report which matched properties the company marks as differentiated and which as commodity. If the column says `unknown`, report unknown. Do not rate scarcity yourself.

**Q7. Broad or focused?** *(lookup, then one sentence of judgement)*
Count two things and keep them apart, because they measure different things:

- **Field coverage**: how many of the Q2 parts have a Band 1 link to this line.
- **Catalogue coverage**: how many of the line's clusters were hit.

Then label the match:

- **Broad across the field**: the line serves most of the parts (default: 4 of 5, or all of fewer).
- **Broad across the catalogue**: most of the line's clusters were hit (default: more than two thirds). Use this only when the line has at least 3 clusters. With one or two, the share says nothing; write "too few clusters to judge".
- **Focused**: neither. Both broad labels can hold at once.

Broad says how little the match discriminates. It does not say how much the field matters to the line. A line whose every cluster is hit is general-purpose, and that is a fact about the line more than about the field. So a broad match is a weak signal: report it with its label and both counts, and never write "broadly relevant". Then name the single narrowest claim you would still stand behind: usually the part where the most differentiated properties coincide. The thresholds are defaults; if the user gives others, use theirs and say so.

**Q8. What can this evidence not show?** *(judgement)*
Write this into the reading, specific to this run. Usual items: application pages show what is marketed, not what has been qualified for this use; nothing here speaks to volume, price or timing; the part breakdown in Q2 is your own and may be wrong, and another reading of the input from Q1 would give different parts; requirements with no tag were not checked at all; a product missing from the list does not mean the company cannot make it.

## The reading

Use this shape. Keep ids visible so a person can check each line against the lists.

```
# Reading: <input>

Input read as: <field | part | company | material>. Other readings: <...>.

## Parts and what the material must do
1. <part>: <requirement>
...

## Broad view
Band 1, backed by the company's pages
- <BLx name>, <role> -> part <n>: <APxx title> (<products>)
  (if the page covers only part of the requirement, add: covers <...>, not <...>)
Band 2, not backed, kept
- <BLx name>, <role> -> part <n>: <one-sentence reason>

## Deep view: <BLx name>
Properties called for: <Txx name, ...>. No tag for: <...>.
Clusters hit: <n of m>: <Cx name (tags)> ...
Differentiated: <...>. Commodity: <...>. Unknown: <...>.

## Breadth
<Broad across the field | Broad across the catalogue | both | Focused>: <a> of <b> parts served, <n> of <m> clusters hit.
Narrowest claim worth checking: <...>.

## What this evidence cannot show
- ...

## Questions for a person
- 2 or 3 questions that a business-line expert could answer and that would change the reading.
```

End every reading with this sentence: *Model-suggested relevance is not technical qualification.*

## Rules

1. **Ids come from the lists.** Every business line, page, product, cluster and tag in the reading must exist in the files. If it does not, write "not in the lists".
2. **Lookups are lookups.** Do not answer a lookup step from memory, even when you are sure. Quote the counts the script prints.
3. **Unbacked links stay, in Band 2.**
4. **Broad is reported as broad**, with which kind of broad, and never as "broadly relevant".
5. **Say what you could not do.** Missing files, missing tags and empty lookups go into the reading, not into a footnote.
6. **Properties belong to clusters.** Do not pin a tag on a single product.

## Worked example

`examples/humanoid-robots.md` runs the whole procedure on the made-up lists in `lists-example/`, with the script output shown.
