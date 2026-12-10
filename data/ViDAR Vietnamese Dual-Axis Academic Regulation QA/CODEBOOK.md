# ViDAR Codebook

Field-by-field reference for `qa/qa_approved.json` and `graph/<doc_id>.json`.
All examples below are taken verbatim from the release files.

---

## 1. `qa/qa_approved.json`

Top level:

```json
{
  "description": "...",
  "items": [ {...}, {...}, ... ]   // 561 question objects
}
```

### 1.1 Fields of each item

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Unique question id, e.g. `"gen-0001"` or `"trial-09"` (`trial-*` ids come from an earlier pilot generation batch, 20 of the 561 questions). |
| `question` | string | The question text, in Vietnamese. |
| `answer_extractive` | string | A verbatim span (or concatenation of spans) copied directly from the cited source content. |
| `answer_abstractive` | string | A natural-language, reworded answer synthesizing the same content — this is the answer form most retrieval/QA evaluation should compare against. |
| `question_type` | string | Interrogative form, e.g. `"What"`, `"How long"`, `"Does"`. A question can carry a compound value like `"How many/Which"` when it has two question foci. |
| `reasoning_type` | array of strings | One or more fine-grained reasoning-skill labels (see §1.2 below) — distinct from `hop_type`, which names the coarse hop-type category. |
| `confidence` | string | The generating model's self-reported citation confidence: `"exact"` (558 of 561) or `"approximate"` (3 of 561). |
| `applicability_dependent` | boolean | `true` if the question looks like a simple lookup but can only be answered correctly by selecting the right version or applicability scope of a provision (a flat retriever can fail on these with no visible sign). 167 of the 387 single-hop questions (43.2%) carry this label. |
| `sources` | array of objects | The gold citation(s) for this question — see §1.3 below. |
| `num_hops` | integer | Number of reasoning hops required, 1 to 6. |
| `hop_type` | string or `null` | `null` for plain single-hop questions (no special category), or one of `"amendment_tracing"`, `"cross_document_comparison"`, `"procedural_synthesis"`, `"cohort_major_scope"`, `"temporal_cohort_scope"` (a compound type combining the temporal and cohort/major axes). |
| `verification` | object | The full multi-model verification trace that approved this question — see §1.4 below. |

### 1.2 `reasoning_type` vocabulary

The 19 values observed across the release (a question can carry more than
one):

`amendment_lookup`, `applicability_check`, `applicability_enumeration`,
`before_after_comparison`, `cohort_comparison`, `compliance_check`,
`cross_clause_comparison`, `cross_confirmation`, `cross_document_diff`,
`cross_major_comparison`, `direct_lookup`, `escalation_tracking`,
`legal_basis_inference`, `list_filtering`, `multi_step_sequencing`,
`numerical_reasoning`, `paraphrasing`, `quoted_text_extraction`,
`source_disambiguation`.

### 1.3 `sources[]` entries

```json
{
  "doc_id": "1539-QD-DNT_2022_quy-dinh-khoa-luan-tot-nghiep",
  "article": 17,
  "clause": "1",
  "point": null
}
```

| Field | Type | Meaning |
|---|---|---|
| `doc_id` | string | Matches a filename (without `.json`) in `graph/` — the document this citation targets. |
| `article` | integer | Article number (Điều) within that document. |
| `clause` | string or `null` | Clause number (Khoản) within that Article, as a string (Clause numbers in the graph are strings, not integers — see §2.3). `null` when the citation targets the Article as a whole, with no specific Clause. |
| `point` | string or `null` | Point letter (Điểm), e.g. `"a"`, when the citation is that granular; `null` otherwise. |

A question can have multiple `sources` entries — average 1.64 per question,
range 1 to 6. Multiple entries can point to different Articles/Clauses of the
*same* document (multi-hop within one document) or to different documents
entirely (`cross_document_comparison`, `amendment_tracing` types).

### 1.4 `verification` object

Every item has at least:

```json
{
  "round1_gpt5":    { "verdict": "approve", "reason": "..." },
  "round1_sonnet5": { "verdict": "approve", "reason": "..." },
  "final_verdict": "approve",
  "resolution_path": "consensus_round1"
}
```

`verdict` ∈ `{"approve", "reject", "missing"}` (`"missing"` = insufficient
grounding — the source doesn't contain enough information to answer as the
question demands, distinct from an outright wrong answer).

If `round1_gpt5` and `round1_sonnet5` disagree, three more keys appear
(`resolution_path` becomes `"consensus_round2_debate"` or
`"majority_vote_3way"`):

```json
{
  "round1_gpt5":          { "verdict": "reject",  "reason": "..." },
  "round1_sonnet5":       { "verdict": "approve", "reason": "..." },
  "round2_gemini":        { "verdict": "approve", "reason": "..." },
  "round2_gpt5_final":    { "verdict": "approve", "reason": "..." },
  "round2_sonnet5_final": { "verdict": "approve", "reason": "..." },
  "final_verdict": "approve",
  "resolution_path": "consensus_round2_debate"
}
```

Every item in this release has `final_verdict: "approve"` — rejected and
insufficiently-grounded candidates were excluded before release.
`resolution_path` ∈ `{"consensus_round1", "consensus_round2_debate",
"majority_vote_3way"}` tells you how contested the verdict was before it
settled on approve.

### 1.5 Identifying the 48 stale-citation questions

Two documents cited by some questions were later **fully replaced** after
those questions were generated:

| Superseded document (`doc_id`) | Replaced by |
|---|---|
| `08-2021-TT-BGDDT_quy-che-dao-tao-trinh-do-dai-hoc` | `56-2026-TT-BGDDT_quy-che-dao-tao-trinh-do-dai-hoc` |
| `70-2014-QD-TTg_dieu-le-truong-dai-hoc` | `99-2019-ND-CP_huong-dan-luat-gddh-sua-doi` |

To find these 48 questions, filter `qa_approved.json` for any item whose
`sources[].doc_id` is one of the two left-column values above. These
questions are **not removed** from this release — they remain valid test
cases against the corpus version they were generated from — but should be
excluded from citation-match retrieval evaluation unless citation staleness
itself is what is being studied.

---

## 2. `graph/<doc_id>.json`

One file per source document, 40 files total. Filename (without `.json`)
equals `doc_id`, the same identifier used in `qa_approved.json`'s
`sources[].doc_id`.

### 2.1 Top-level structure

```json
{
  "doc_id": "08-2021-TT-BGDDT_quy-che-dao-tao-trinh-do-dai-hoc",
  "source_file": "08-2021-TT-BGDDT_quy-che-dao-tao-trinh-do-dai-hoc.pdf",
  "page_count": 12,
  "pages_with_error": [],
  "document": { ... },
  "articles": [ { ... }, ... ]
}
```

| Field | Meaning |
|---|---|
| `doc_id` | Normalized document identifier, matches the filename and `sources[].doc_id` in the QA file. |
| `source_file` | Original PDF filename before extraction. |
| `page_count` | Total pages in the source PDF. |
| `pages_with_error` | Page numbers (if any) where extraction reported a problem — empty for every document in this release. |
| `document` | Document-level metadata — see §2.2. |
| `articles` | The Article → Clause → Point hierarchy — see §2.3. |

### 2.2 `document` object

```json
{
  "document_number": "08/2021/TT-BGDĐT",
  "issued_date": "2021-03-18",
  "title": "Ban hành Quy chế đào tạo trình độ đại học",
  "issuing_body": "Bộ Giáo dục và Đào tạo",
  "legal_basis": [
    {
      "document_number": "69/2017/NĐ-CP",
      "date": "2017-05-25",
      "content": "Nghị định số 69/2017/NĐ-CP ngày 25 tháng 05 năm 2017 ..."
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `document_number` | The document's own official number, as printed (not yet normalized to the `doc_id` form). |
| `issued_date` | ISO 8601 date (`YYYY-MM-DD`) when available; some older or unclear-numbered documents have this missing. |
| `title` | Document title. |
| `issuing_body` | Issuing authority, as printed in the source (not normalized — e.g. "Bộ Giáo dục và Đào tạo", "HIỆU TRƯỞNG TRƯỜNG ĐẠI HỌC NGOẠI NGỮ - TIN HỌC THÀNH PHỐ HỒ CHÍ MINH", "Thủ tướng Chính phủ" all appear as distinct strings for conceptually the same category of authority). |
| `legal_basis` | Array of documents this one is legally grounded on (its "Căn cứ ..." preamble citations) — each entry is a `{document_number, date, content}` object. This is a document-level citation, independent of any Article/Clause-level `references`. |

### 2.3 `articles[]` — the Article/Clause/Point hierarchy

```json
{
  "chapter": "CHƯƠNG I: NHỮNG QUY ĐỊNH CHUNG",
  "number": 1,
  "number_suffix": null,
  "title": "Phạm vi điều chỉnh và đối tượng áp dụng",
  "clauses": [ { ... }, ... ]
}
```

| Field | Meaning |
|---|---|
| `chapter` | Enclosing chapter heading, when the source document has one; `null` otherwise. |
| `number` | Article number (Điều N). |
| `number_suffix` | Letter suffix for an article inserted between two existing ones without renumbering (e.g. Article 66 followed by a later-inserted "Article 66a" — `number_suffix: "a"`). `null` for ordinary articles. |
| `title` | Article title/heading, when present. |
| `clauses` | Array of Clause objects — see below. |

Note: when the same document restarts its own Article numbering partway
through (e.g. a short wrapper, Articles 1–3, followed by an attached
Regulation that restarts at Article 1), this file does **not** carry an
explicit field marking the boundary — it can be detected from the raw
sequence of Article `number` values in the `articles` array: a boundary
occurs wherever a `number` is smaller than the one immediately before it, in
array order.

Clause object:

```json
{
  "number": "4",
  "content": "Đối với mỗi hình thức đào tạo, chương trình đào tạo cần cung cấp kế hoạch học tập chuẩn toàn khoá để định hướng cho sinh viên.",
  "points": [
    { "letter": "a", "content": "..." },
    { "letter": "b", "content": "..." }
  ],
  "references": [],
  "supersedes": [],
  "applicability": null
}
```

| Field | Meaning |
|---|---|
| `number` | Clause number (Khoản N), as a **string** (not an integer — some clauses carry compound or lettered forms). `null` for a clause-less block of article-level text (e.g. an entry-into-force paragraph that isn't numbered as a Khoản). |
| `content` | The Clause's own text, excluding its Points' text. |
| `points` | Array of `{letter, content}` objects — Điểm a, b, c... under this Clause. Empty array when the Clause has no Points. |
| `references` | Array of citation strings extracted from this Clause's text (e.g. `["điểm a khoản 1 Điều 14 Nghị định số 99/2019/NĐ-CP"]`) — plain pointers to other content, distinct from `supersedes` (amendment events). Empty array when the Clause cites nothing. |
| `supersedes` | Array of amendment/replacement event objects raised by this Clause — see §2.4. Non-empty for only a small fraction of clauses (92 total across all 40 documents). |
| `applicability` | `null`, or an object recording a cohort/time/major scope condition — see §2.5. |

### 2.4 `supersedes[]` — amendment events

```json
{
  "action": "replaces",
  "target_document_number": "25/2006/QĐ-BGDĐT",
  "target_date": "2006-06-26",
  "target_scope": null
}
```

| Field | Meaning |
|---|---|
| `action` | One of `"repeals"` (37 across the release), `"amends"` (28), `"replaces"` (23), `"supersedes_for_cohort"` (4 — a document replaces an older one only for newly enrolled cohorts, while earlier cohorts remain under the old document). |
| `target_document_number` | The document number this event affects, as cited in the text (not yet normalized to a `doc_id`). |
| `target_date` | Issue date of the target document, when stated in the source text; `null` otherwise. When missing, it can often be filled in from the target document's own `issued_date`, if that document is present in this release. |
| `target_scope` | Free-text description of which part of the target document is affected, when the source text specifies one (e.g. `"những quy định về sinh viên và công tác sinh viên của các đại học, học viện, trường đại học"`); `null` when the event affects the whole target document. |

An event's direction can be inferred by comparing its `target_date` (filled
in as above when missing) against the `issued_date` of the document that
contains the Clause raising the event: if the target date is *later* than
the containing document's own issue date, the event could not have been
self-declared (a document cannot state it was amended by something that
didn't exist yet) — it must instead be a note on the older document pointing
forward to a newer one. If the target date is earlier or equal, the event is
a normal, self-declared reference to an older document. If either date is
missing, the direction can't be determined from this information alone.

### 2.5 `applicability` — cohort/time/major scope

```json
{
  "scope_text": "Quy chế này áp dụng đối sinh viên bậc đại học được đào tạo theo hình thức chính quy từ khóa 2021. Các khóa trước 2021 vẫn áp dụng quy định số 06/QyĐ-ĐNT ngày 28/8/2013.",
  "applies_from": "từ khóa 2021",
  "applies_until": null,
  "applies_from_year": 2021,
  "applies_until_year": null,
  "majors": []
}
```

| Field | Meaning |
|---|---|
| `scope_text` | The verbatim sentence(s) establishing the applicability condition. |
| `applies_from` / `applies_until` | Free-text form of the cohort/time boundary, as stated in the source (not always a clean year — may read "từ khóa 2021" or similar). `applies_until` is `null` unless the source explicitly states an end boundary — the default is that a provision remains valid until superseded by some other event. |
| `applies_from_year` / `applies_until_year` | Integer-normalized form of the above, enabling numeric range queries (e.g. "does this Clause apply to a cohort-2024 student?" → `applies_from_year <= 2024 AND (applies_until_year IS NULL OR applies_until_year >= 2024)`). `null` when the text form couldn't be normalized. |
| `majors` | List of standardized major names this Clause applies to, when the source is structured as a per-major table (e.g. a table with one row per major, each row applying only to that major). Empty list when the Clause's applicability is cohort/time-scoped only, with no major restriction (as in the example above — a *time*-scoped clause with no major-specific condition, hence `majors: []`). |

### 2.6 Reconstructing a property graph

These 40 files are structured so they can be loaded directly into a property
graph, with a schema like:

```
(:Document {doc_id, document_number, title, issued_date, issuing_body})
(:Article  {id, number, number_suffix, title, chapter})
(:Clause   {id, number, content, applies_from_year, applies_until_year, ...})
(:Point    {id, letter, content})
(:AmendmentEvent {action, target_document_number, target_date, target_scope})
(:Major    {name})

(Document)-[:HAS_ARTICLE]->(Article)
(Article)-[:HAS_CLAUSE]->(Clause)
(Clause)-[:HAS_POINT]->(Point)
(Document)-[:CITES]->(Document)                 // from document.legal_basis
(Clause)-[:RAISES_EVENT]->(AmendmentEvent)       // from clause.supersedes
(AmendmentEvent)-[:AFFECTS]->(Document)          // event.target_document_number, resolved
(Clause)-[:APPLIES_TO_MAJOR]->(Major)            // from clause.applicability.majors
```

`Article.id` / `Clause.id` / `Point.id` are not stored as explicit fields in
this release's JSON — they can be derived from `doc_id` + Article `number`/
`number_suffix` + Clause `number` + Point `letter`, since the nesting in
`articles[].clauses[].points[]` already encodes the same information
positionally. The standardized 23-major catalog itself is not included in
this release as a separate file; `applicability.majors` lists major names as
free strings.
