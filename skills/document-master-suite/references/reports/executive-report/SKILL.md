---
name: executive-report
description: Writes 1-3 page executive reports and decision memos answer-first (BLUF and the Pyramid Principle), with a conclusion title, decision required, 3-5 sourced numeric findings, options with trade-offs, risks, owned and dated next steps, and a Pandoc-ready Markdown template. Use when asked to write an executive report, executive summary, decision memo, management brief, board paper, laporan eksekutif, ringkasan eksekutif, or memo keputusan, or to shorten a long report for leadership.
---

# Executive Report

## Contents
- Overview
- When to Use
- Structure
- Workflow
- Writing Headline Findings
- Presenting Numbers
- What to Cut
- Example Skeleton (Bahasa Indonesia)
- Checklist
- Pitfalls

## Overview

An executive report exists to get a decision made. The reader has a few minutes and will often stop after the first paragraph, so that paragraph must contain the answer. Everything after it is evidence the reader can check if they doubt the answer.

Two rules organize it:

- **BLUF (bottom line up front).** The conclusion and the decision required come first, before background or method.
- **Pyramid Principle** (Minto). One governing thought at the top; three to five supporting points below it, each of which answers "why?" or "how?" about the governing thought; evidence under each point. Points at the same level do not overlap and together cover the argument.

```
Governing thought:   Close the Surabaya warehouse by Q3 2027; it cuts logistics cost 18%.
 ├─ Point 1: Surabaya runs at 54% utilization; Cikarang has room for its volume.   → evidence
 ├─ Point 2: Delivery times to East Java customers stay within the 48-hour SLA.    → evidence
 └─ Point 3: The one-time cost of IDR 6.5 bn pays back in 11 months.               → evidence
```

Writing style follows [plain-style](../../foundations/plain-style/SKILL.md); sources follow [source-validation](../../foundations/source-validation/SKILL.md). This file covers only what is specific to executive reports.

## When to Use

- A decision-maker must approve, choose, or note something, and has limited time.
- Summarizing a detailed report: write the executive summary of a [detailed report](../detailed-report/SKILL.md) with the same rules.
- Status reports to leadership where something has changed and action may be needed.

Not for: exploratory analysis without a recommendation (write a detailed report), or academic abstracts (see the academic-manuscript topic).

## Structure

| Part | English heading | Indonesian heading | Content | Length |
| :--- | :--- | :--- | :--- | :--- |
| Title | (title) | (judul) | The conclusion as a sentence, not the topic | 1 line |
| Purpose | Purpose | Tujuan | The decision this supports and its deadline | 1 sentence |
| Decision | Decision required | Keputusan yang diperlukan | Approve / choose / note, by whom, by when | 1 sentence |
| Recommendation | Recommendation | Rekomendasi | What to do, effect with number, cost, key condition | 2–4 sentences |
| Findings | Key findings | Temuan utama | 3–5 headline findings, each with a number and source | half a page |
| Options | Options considered | Opsi yang dipertimbangkan | 2–4 options incl. status quo, with trade-offs | 1 table + 1 paragraph |
| Risks | Risks and mitigations | Risiko dan mitigasi | Specific risks, impact, mitigation, owner | 2–5 rows |
| Next steps | Next steps | Langkah selanjutnya | Action, owner, due date | 2–6 rows |
| Appendix pointer | Sources and appendix | Sumber dan lampiran | Where the full analysis and sources are | 1–3 lines |

Template: [templates/executive-report.md](templates/executive-report.md) (Pandoc Markdown, placeholders in brackets). Build it with the [document-production](../../production/document-production/SKILL.md) pipeline.

## Workflow

1. **Name the reader and the decision.** Write down who decides, what they decide, and by when. If there is no decision, there is no executive report; there is a status note.
2. **Write the governing thought** as one sentence that a reader could act on. Test: could someone disagree with it? "Logistics cost analysis" cannot be disagreed with; "Close the Surabaya warehouse" can.
3. **Group the support** into 3–5 points that each answer "why?" or "how?". Check that no two points say the same thing and that removing any one would weaken the case.
4. **Attach evidence** to each point: the number, where it comes from, and the date of the data. Verify each source per source-validation before it goes in.
5. **List the options**, including "do nothing", with the same criteria for each. Show why the recommended one wins on the criterion that matters most, and what it loses.
6. **Name the risks** that would change the decision, each with a mitigation and an owner.
7. **Write the next steps** as verb-first actions with a named owner and a date.
8. **Write the title last** as the conclusion sentence, shortened.
9. **Cut** (see What to Cut), then check length: 1–3 pages including the table.
10. **Produce** DOCX or PDF and read the output once as the decision-maker would: first paragraph only. If that paragraph does not contain the decision, rewrite it.

## Writing Headline Findings

A headline finding is a full sentence that states the fact and its size. The reader should not need the supporting sentence to know what was found.

| Weak (topic label) | Strong (headline finding) |
| :--- | :--- |
| Warehouse utilization | Surabaya runs at 54% utilization against 88% in Cikarang (WMS data, Jan–Oct 2026). |
| Customer impact analysis | Moving East Java orders to Cikarang adds 9 hours to median delivery, still inside the 48-hour SLA. |
| Kinerja penjualan | Penjualan segmen UMKM turun 12% (Rp4,1 miliar) pada Q3 2026 karena 310 pelanggan tidak memperpanjang kontrak. |
| Significant cost savings | Annual logistics cost falls from IDR 41.2 bn to IDR 33.8 bn (-18%). |

Rules:
- One number per finding where possible, with unit, period, and comparison base.
- Source after the finding: a citation, a dataset with date, or an appendix table.
- Order findings by their weight in the decision, not by the order of analysis.
- If a finding is uncertain, say how: "between 14% and 22% depending on fuel price (Appendix A, Table A2)".

## Presenting Numbers

- **One** table of numbers or **one** grayscale chart in the body, not both. Risk and next-step lists may be simple tables; they are not data displays.
- The options table compares the same criteria for every option, in the same units, with the unit in the column header.
- Round to what the decision needs: IDR 33.8 bn, not IDR 33,812,450,000. Keep full figures in the appendix.
- Give the comparison base for every change: "-18% vs 2026 actual", "+2 percentage points vs plan".
- Charts follow the figure rules in plain-style: grayscale, direct labels, caption below with the takeaway, bars from zero.

## What to Cut

- Background the reader already knows. One sentence of context at most, after the recommendation.
- Method description beyond one line ("Based on WMS data Jan–Oct 2026 and carrier quotes from November 2026"). Method belongs in the appendix or detailed report.
- Findings that do not bear on the decision, however interesting.
- Every number not used in the argument.
- Introductions to sections ("This section presents..."), closing summaries, and thank-you notes.
- Decoration: logos beyond one on the title line, colored boxes, icons, traffic-light colors. Use words ("High", "Medium") instead of colored cells.

## Example Skeleton (Bahasa Indonesia)

```markdown
---
title: "Tutup Gudang Surabaya pada Q3 2027 untuk Menekan Biaya Logistik 18%"
subtitle: "Laporan eksekutif untuk Rapat Direksi, 2027-01-12"
author: "Divisi Supply Chain"
date: "2026-12-17"
lang: id-ID
---

**Tujuan.** Meminta persetujuan Direksi atas konsolidasi gudang sebelum kontrak sewa Surabaya diperpanjang pada 2027-03-31.

**Keputusan yang diperlukan.** Setujui opsi B paling lambat 2027-01-12.

# Rekomendasi
Konsolidasikan Gudang Surabaya ke Cikarang paling lambat September 2027. Biaya logistik tahunan turun dari Rp41,2 miliar menjadi Rp33,8 miliar (-18%) dengan biaya satu kali Rp6,5 miliar; balik modal dalam 11 bulan. Penghematan bergantung pada negosiasi ulang kontrak ekspedisi sebelum Juni 2027.

# Temuan utama
1. **Utilisasi Gudang Surabaya 54%, sedangkan Cikarang 88% dengan kapasitas sisa 14.000 palet.** (Data WMS, Jan–Okt 2026; Lampiran A, Tabel A1.)
2. **Waktu kirim median ke Jawa Timur naik 9 jam, tetap di bawah SLA 48 jam.** (Simulasi rute, Lampiran B.)
3. **Biaya satu kali Rp6,5 miliar kembali dalam 11 bulan.** (Lampiran A, Tabel A3.)

# Opsi yang dipertimbangkan
# Risiko dan mitigasi
# Langkah selanjutnya
# Sumber dan lampiran
```

## Checklist

- [ ] Title states the conclusion; first paragraph contains the recommendation and the decision required with a date
- [ ] 3–5 findings, each a full sentence with a number, unit, period, comparison base, and source
- [ ] Every source verified per source-validation; every number traceable to a source or appendix
- [ ] Options include the status quo and are compared on the same criteria in the same units
- [ ] Risks are specific events with impact, mitigation, and owner; next steps have owner and date
- [ ] At most one data table or one grayscale chart; no color, icons, or emoji
- [ ] 1–3 pages; no background, method, or finding that does not bear on the decision
- [ ] plain-style self-review checklist passed

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Report follows the order of the work (background, method, findings, conclusion) | Reverse it: recommendation, findings, options, then pointer to method |
| Title is a topic ("Warehouse Review 2026") | Title is the conclusion ("Close the Surabaya warehouse by Q3 2027") |
| Findings are labels ("Cost analysis") | Write the finding as a sentence with its number |
| Recommendation hedged into nothing ("consider exploring options") | Name one option, its effect, and the condition it depends on |
| Only one option shown | Always include the status quo and at least one alternative |
| Next steps without owners or dates ("further analysis needed") | Each step: verb, named owner, date |
| Traffic-light colors for risk | Words in a column: Low / Medium / High |
| Numbers with false precision or no comparison base | Round to the decision's needs; state "vs" what |
