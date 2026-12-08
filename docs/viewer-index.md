# Reader index and website migration

## What identifies a card

A stable `note_id` identifies a whole physical card or explicitly ordered group. Each scan has an `image_id`, a one-based order and its original size and SHA-256. The association between a transcription page and its scan is the image ID. The scan filename supplies physical ordering within a set. Numbers come from the saved or corrected `identifiers` fields, and may be missing, duplicated, suffixed, padded or written as a range. Folder attribution and review status remain separate from the historical text.

## Portable reader archive, version 2

`fieldnotes export --viewer-only` builds `Field_notes_index/index.json` plus immutable JSON objects. All files use UTF-8. A reference is the lowercase SHA-256 of the referenced file's exact bytes. It resolves to `<reference>.json` in the same directory on either host. Keep related files private until a specific snapshot has been reviewed for public display.

| Resource | Contents | When read |
| --- | --- | --- |
| `index.json` | Kind, schema version, counts, page size, collectors, their sets, set-directory references, ID-directory and identifier-directory references, and a digest of sorted active IDs joined with LF | Each request starts from the current manifest |
| Set directory | Ordered array of references to set pages | Opening a set or calculating neighbors |
| Set page | Up to 40 card summaries with stable ID, collector folder, all set memberships, numbers as written, species, reading state and page count | One page at a time |
| ID directory and buckets | First two hex digits after `note_` select a bucket. Each entry contains a note-object reference and zero-based positions within its sets | Resolving a bookmark or an image request |
| Number directory and buckets | Exact-label buckets and candidate buckets for decimal ranges. Each carries compact summary rows. The resolver confirms the full label or range and scopes results to the selected collector | Searching an identifier |
| Text search directory and chunks | One ordered list of search chunks per collector folder | On a free-text search |
| Note | Catalogue fields, page text, annotations, translations, evidence, summary, review states and ordered original-scan manifest. May include private transport mappings | Opening one card and verifying its selected scan |
| Original JPEG | Exact source bytes, located by relative path or optional mapped Drive ID | Opening a card loads each scan in order. Enlargement reuses the displayed image. |

The home response contains set names and counts. The index contains no embedded JPEGs, generation prompts, raw failed responses or technical logs. The journal and staff exports retain the complete history. The local export can retain older immutable objects. Use the managed publisher or the exact file dictionary returned by `viewer_files` to stage only resources reachable in the selected build.

### Collector text search contract

New v2 manifests include a `text_search` reference. Resolve it through the same SHA-256 object loader as `lookup`. Its JSON shape is `{"version":1,"collectors":[{"name":"Carriker","chunks":["<sha256>"]}]}`. An empty selection has an empty collectors array. Older v2 manifests omit this field and support identifier lookup.

Each chunk is a JSON array of existing set-page summary rows plus one string, `text`. Each selected active card occurs exactly once under its `catalogue.collector_folder`, in scan order, including cards that span sets. Use `sets` on the summary for display. A selected collector reads only its chunks. **All collectors** reads the same chunks for every collector in directory order. The target chunk size is 256 KiB. A longer card occupies a chunk by itself.

The text includes each ordered page and its annotations, catalogue species and numbers, collector attribution, source and normalized metadata values, entry labels, translations, summary and reading notes. Each distinct field occupies a line. Runs of whitespace within a field become one space, so a phrase can span a line break in the manuscript. Original text stays in the card object. Search uses a trimmed, whitespace-collapsed query and a case-insensitive NFC substring match within a field. Digits also match members of written catalogue ranges. A stable note ID resolves directly. Use the existing identifier lookup for old `number` URLs.

### Order, search and updates

- Sets follow the first scan's natural collector/folder/filename order. Each set lists whole cards. A card with pages filed in multiple sets is visible from each such set, and keeps its original page order. Collector and archive totals count the card once.
- The header's notepad opens a uniformly random published card. The server draws a position using set counts, reads the corresponding browse page and opens that card in one browser request. Only the first set membership counts for cards filed across sets. The JPGs load separately.
- Exact search trims outer whitespace and folds ASCII case. Leading zeros and punctuation remain significant. Range and compound-number lookups use the existing field-note rules, including abbreviated endpoints and padded ranges. The reader returns every match and paginates the result. A stable archival ID can also be entered in the search field.
- A note's content hash binds each scan request to the reading the visitor opened. A changed card prompts a reload. An unchanged card can remain open through an unrelated update. Readers reject missing, duplicate or mismatched index resources. Small immutable objects can use Apps Script's per-user cache after an access check.
- Publication reuses the existing ownership journal, archive-before-replacement checks and atomic local writes. The manifest is written last. Drive for desktop transfers each file independently. A partially synced publication can require a reload once synchronization finishes.
- To add another collector or set, admit its scans to inventory, apply readings or reviews when available, and publish again. No change to UI code or collector configuration is needed.

## Bookmarks

Append these parameters to the Apps Script deployment URL. The hosted website base is `/birds/field-notes/`. The same query string identifies the same reading on either host.

| View | Query |
| --- | --- |
| Collector | `?collector=Carriker` |
| Set, second list page | `?collector=Carriker&set=Carriker%2Fset1&p=2` |
| Text across collectors | `?q=forest` |
| Text in one collector | `?q=forest&collector=Carriker` |
| Number across collectors | `?number=8420` |
| Number in one collector | `?number=8420&collector=Carriker` |
| Random whole card, then a bookmark to the chosen card | `?note=random` |
| Whole card, scrolled to the second scan | `?note=<stable-note-id>&page=2` |

The reader accepts existing numeric shortcuts and uses `q` or `query` for free text. Copied note links omit search context. Links inside a set or result list carry the browse context so previous/next and the return link lead to the matching rows. Browser Back works with ordinary page URLs. Existing website rules for correspondence aliases and bare egg numbers should continue to resolve to their current readers.

## Prompt for the website project

> Add collector-wide full-text search to the existing field-note reader at `/birds/field-notes/`. Use the search contract in the sibling museum-field-note-transcriber repository's `docs/viewer-index.md`. A current local snapshot is at `../museum-field-note-transcriber/local/exports/Field_notes_index/index.json`.
>
> In `field_notes_collection.py`, follow the v2 manifest's optional `text_search` reference with the existing hash-checked snapshot reader. Validate the directory version, collector names, summary rows, text type, and exact once-only coverage of the selected cards. Stage the validated chunks and directory as public immutable objects using the existing field-notes upload list. Point the public catalogue at the staged directory and publish that catalogue last. Keep older snapshots usable for catalogue-number lookup.
>
> Update `dist/field-notes/index.html` and `reader.js` so the search box accepts a word, phrase, number or stable note ID. Load search chunks on demand for the selected collector, or for every collector under All collectors. Match case-insensitive substrings, including phrases across transcription line breaks, and numeric range members. A search from a set should cover the collector's whole collection. Keep one result per card, scan order, pagination, previous/next and return-to-results context. Preserve existing number, range, set and page bookmarks.
>
> Test with two collectors, a reverse-page phrase, a multi-set card, a range member, and an older snapshot. Run the website's Python and browser checks, then prepare and preview locally. For a real-data check on the prepared Carriker snapshot, `forest` should find 334 cards and `river` 62 in either scope. Leave changes unstaged and uncommitted. Hosting access and live upload require my separate authorization.
