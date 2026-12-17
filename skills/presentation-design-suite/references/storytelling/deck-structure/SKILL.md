---
name: deck-structure
description: Plans the storyline and structure of a presentation, covering the one-sentence message, section plan, agenda (daftar isi) and section dividers, action titles, slide budget per minute, standard structures for thesis defense / research dissemination / business proposal / executive briefing, appendix and backup slides, and speaker notes. Use when starting a presentation, a deck feels disorganized or has no daftar isi, titles are just topic labels, or when preparing sidang, seminar, diseminasi, pitch, or management briefing slides.
---

# Deck Structure

## Contents
- Overview
- Workflow
- Structures by Purpose
- Action Titles
- Agenda and Dividers
- Slide Budget
- Appendix and Backup
- Speaker Notes
- Checklist
- Common Pitfalls

## Overview

Audiences forgive plain design; they do not forgive getting lost. Structure is what makes a deck feel "rapi": the audience always knows what the point is, where they are, and what comes next. Decide the structure in text before opening any design tool.

## Workflow

1. **Write the message in one sentence.** "The new scheduling method cuts waiting time by a third but needs daily data" or "The pricing reference system raises margin 3–4 points without new headcount." If you cannot, you are not ready to make slides.
2. **List the 3–6 sections** that a skeptical audience needs to accept the message. These become the agenda.
3. **Write one action title per slide** under each section (see below). Read the titles in order: they should tell the whole story without the slide bodies.
4. **Choose a pattern per slide** (`design/slide-patterns`): what is the best visual form of this one claim?
5. **Move everything else** to speaker notes, the appendix, or a handout.

## Structures by Purpose

| Purpose | Sections (typical) |
| :--- | :--- |
| Thesis defense / sidang | Latar Belakang → Rumusan Masalah → Tujuan & Batasan → Tinjauan Pustaka (brief) → Metode → Hasil → Pembahasan → Kesimpulan & Saran |
| Research dissemination / seminar | Masalah & celah → Pertanyaan penelitian → Metode → Temuan utama (2–3) → Implikasi → Keterbatasan |
| Business proposal / innovation pitch | Ringkasan eksekutif → Kondisi saat ini (masalah + bukti) → Solusi → Cara kerja → Dampak (angka) → Implementasi & biaya → Keputusan yang diminta |
| Executive briefing | Rekomendasi/keputusan → 3 alasan dengan angka → Risiko → Langkah berikutnya (owner, tanggal) |
| Progress report | Status vs rencana → Pencapaian → Masalah & mitigasi → Rencana periode berikut → Bantuan yang dibutuhkan |
| Training / user guide | Tujuan → Peta modul (agenda) → Modul per langkah (screenshot + langkah bernomor) → Latihan → Ringkasan & kontak bantuan |

For business audiences put the answer first (an executive summary slide right after the agenda). For academic audiences follow the expected order but still state the main finding early ("Temuan utama: ...") so the audience knows what to listen for.

## Action Titles

| Topic label (avoid) | Action title (use) |
| :--- | :--- |
| Hasil | Metode baru memangkas waktu tunggu 32% pada jam sibuk |
| Dataset Penelitian | 18 bulan data transaksi dari 3 cabang, 41.000 baris |
| Kondisi Saat Ini | Estimasi biaya dimulai dari nol karena data historis tersebar |
| Dampak Bisnis | Margin naik 3–4 poin dengan sumber daya yang sama |

Rules: a full sentence or claim, ≤ 2 lines, specific numbers where they exist, consistent case (sentence case for academic, uppercase allowed for editorial headings if short). Each title must be different; "Kesimpulan (2)" means you should merge or retitle by what differs.

## Agenda and Dividers

- **Agenda (Daftar Isi)** after the cover: numbered sections (01, 02, ...), the same names used on dividers. 3–6 sections; more means the grouping is wrong.
- **Section dividers** before each section: section number, section title, and the agenda with the current section highlighted. They give pacing and let latecomers catch up.
- Skip dividers for decks under ~10 slides; keep the agenda.
- Optional: a small section label or number badge on content slides (the `editorial-bold` theme does this).
- The builder generates agenda, dividers, and numbering from the outline sections, so they can never disagree.

## Slide Budget

- Roughly **1–2 minutes per content slide**. A 15-minute dissemination: 8–12 content slides plus cover, agenda, dividers, closing.
- Sidang: follow the faculty's time limit; put derivations, extra tables, and code in backup slides.
- If you are cutting for time, cut slides, not words-per-slide speed.

## Appendix and Backup

After the closing slide, add "Lampiran" slides: full tables, extra charts, methodology details, anticipated questions. Number them (A1, A2) and reference them verbally ("detailnya ada di lampiran A2"). This is where the raw data goes, never in the main flow.

## Speaker Notes

- Every content slide gets notes: the 2–4 sentences you will say, the key number, and the transition to the next slide.
- Notes carry detail the slide does not (definitions, caveats, sources in full).
- The builder takes `notes:` per slide in the outline.

## Checklist

- [ ] One-sentence message written
- [ ] 3–6 sections; agenda slide after the cover; dividers per section (decks ≥ 10 slides)
- [ ] Every title is an action title; titles alone tell the story; no duplicate titles
- [ ] Answer/main finding stated early
- [ ] Slide count fits the time (≈ 1–2 min per content slide)
- [ ] Detail moved to notes or appendix; notes filled for every content slide
- [ ] Closing slide states the takeaway or the decision requested, then contact

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| No agenda; audience cannot see the structure | Agenda after cover + dividers |
| Topic-label titles ("Hasil", "Dataset") | Action titles that state the finding |
| Two slides with the same title | Merge, or title each by its own point |
| The conclusion is first mentioned on the last slide | State the main finding early, repeat at the end |
| "Terima Kasih" slide with nothing else | Put the one-line takeaway or the requested decision above the contact details |
