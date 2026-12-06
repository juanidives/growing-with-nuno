---
name: check-creative
description: Checklist to verify marketing pieces (Amazon A+ Content, ads, posts, pins, short videos and their captions) before Juani sees them. Used by the verifier agent.
---

# Check: creative pieces

Check each piece against written rules. Every item points to the file that holds the rule. Read that file; never rely on memory. Taste goes to open questions.

## 1. Critical: any failure blocks the piece

Sources: `content/canon/characters/`, `content/canon/style/art-direction.md`, `content/canon/brand.md`, `content/canon/series.yaml`

- Characters keep their approved identity and anatomy.
- Only approved art, and nothing copied from outside characters or brands.
- No event of a later book and no ending of a published book is revealed.
- No invented review, sale, award or result, and no educational or therapeutic promise.
- No image or data of a real child.
- Book facts (title, pages, scenes, activities, size, ISBN) match `book_spec.json` and `content/canon/format.md`. No placeholder is visible.

## 2. Channel rules

Source: the campaign file in `content/marketing/campaigns/`

- The piece follows the size, text and content rules listed there for its channel.
- Each rule carries a source and a date. An undated rule is a `major` finding.

## 3. Message

Source: `content/marketing/strategy.md`

- One reader, one message, one action where the channel allows it.
- The text speaks to the adult who buys, in US English.
- The tone matches `content/canon/brand.md`.

## 4. Score

Score each piece from 1 to 5 on: fidelity to the world, originality, emotional impact, difference from competitors, storytelling, relevance for families, visual coherence, legibility on a phone, technical quality, reuse across the series.

- Target: 40 of 50, with nothing under 3. A lower score is a `major` finding.
- The score is a judgment: give one line of reason for each number under 4.
- Text-only pieces: skip the visual criteria and say so.
