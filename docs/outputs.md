# Reading files, catalogue and publication

The default source of truth is `local/collection/journal.jsonl` with its sibling `blobs/` directory. Back them up together, along with the field-note quota file if you plan to resume requests. Keep private mappings, staff patches and profiles under `local/`. A journal or technical export may contain exact prompts, private context, raw text and reviewer information.

Run `& $py -m fieldnotes export` to rebuild the current collection under `local/exports`. This reads saved versions and review decisions, including retained records with unavailable scans. It does not need a service key, mounted scan root, or new reading.

Sets do not need all their transcriptions finished before export or publication. Both the set text readers and the indexed viewer include every active inventoried card, preserving its scan references and current status. Completed readings appear normally; failed or unprocessed cards indicate that no complete transcription is available. Partial raw responses remain in the local detailed reports and history, rather than being presented as completed readings in the indexed viewer. After another transcription run, repeat export/publication to update the same cards. Admitting a set with `inventory --complete-set` means its scanning is finished, not its transcription.

| Output | Use |
| --- | --- |
| `readable/note_<id>.txt` | One file for every note, including unavailable or failed records. Whole pages with original path and image ID, catalogue details, summary, notes, translations, states and review reasons. |
| `details/note_<id>.txt` | Staff reading plus selected result, provenance, correction history or available partial response. Follow journal attempt references for original response blobs and other revisions. |
| `combined.txt`, `collectors/collector_<hash>.txt` | Collection and folder readings for active notes, ordered by collection number. The collector filename comes from its folder label. Metadata changes do not rename note files. |
| `records.json` | Versioned inventory, selected canonical/reviewed records and authorities, including unknowns and retired groups. Previous revisions remain in the journal. |
| `catalogue.csv` | One row per note with identity, active flag, folder/display attribution, species and number labels, states, page count, summary and report path. The `scan_sets` column lists the physical folders beneath a collector, such as `Carriker/set1`. |
| `images.csv`, `entries.csv` | Ordered page membership, source properties, image IDs and section labels. The `side` column of `images.csv` identifies an explicitly paired Front or Back. Images can also occur in retired group history. |
| `identifiers.csv`, `taxa.csv`, `localities.csv`, `dates.csv`, `observations.csv` | One row per item. Keys are `note_id`, array name and zero-based `item_index`. `entry_id` links the passage, `value` is the source reading, and `details_json` contains type-specific fields. |
| `evidence.csv` | `note_id`, field or array name, item index, image and optional entry ID, quotation or location. `metadata.collector` names a note-wide metadata field. |
| `Field_notes_viewer.json` | Private working export with relative paths, ordered scan references, saved readings, display fields and restricted provenance. Keep the full file off public hosting. |

The UTF-8 CSVs include a byte-order mark and quote multiline fields. Import identifier, namespace, date-as-written and ID columns as **Text**. A spreadsheet may otherwise coerce `0012`, ranges or partial dates. For spreadsheet safety, text beginning with a formula marker or leading control character is prefixed with an apostrophe. Canonical JSON and reading text retain the original characters. Blank CSV cells represent missing values. The comma-separated display label in the main catalogue cannot reconstruct the identifier array.

## Optional managed publication of working copies

Ordinary export and transcription write under the local output path. The explicit publication command builds the reader archive under `Field_notes_index/` and writes one UTF-8 text file per scan set to the chosen destination. For example, scans in `Carriker/set1/` and `Carriker/set2/` produce `Carriker/set1.txt` and `Carriker/set2.txt`, beside their scan folders. Each reader is ordered by collection number and keeps all pages of each note together. A note that spans several sets appears in full in each applicable reader. Scans filed directly under a collector or at the collection root go into `Unfiled_transcriptions.txt` in that folder. The command also writes `Field_notes_viewer.json` at the destination root.

Keep the managed destination and local export tree in separate directories. The journal remembers ownership, previous hashes and archives. Each publication requires an explicit destination.

```powershell
# For a local trial, create a dedicated destination outside the scan tree.
New-Item -ItemType Directory -Force local/publication-trial | Out-Null
& $py -m fieldnotes publish --destination local/publication-trial
# Later, only when the destination and disclosure are authorized:
$destination = 'G:\My Drive\Field Notes'
& $py -m fieldnotes publish --destination $destination
# With verified optional image mappings, add: --mapping local/drive-mapping.json
```

Existing unowned files and externally edited files stop publication. Superseded managed bytes are archived in local store blobs, with the path-to-archive mapping recorded in the pending publication event. If the same store previously published a combined collection reader or individual readers to this destination, the next explicit publication archives and retires those managed copies. Ownership is journalled before writes, each file is replaced atomically, and a completed event records the resulting hashes. After interruption, resolve any external edit and repeat the explicit command with the same store. Back up the store because deleting it also loses ownership evidence.

Managed paths in the scan tree are excluded from later discovery for that store. Scans, unrelated text and other applications' outputs are never adopted. Keep the viewer JSON private even when the web viewer is intended for public use.

When the destination is on Drive, synchronization transfers those working copies under the owner's existing sharing settings.

## Apps Script index publication

The `publish`, `prepare`, `export`, `inventory` and `dry-run` commands announce startup and report progress on standard error. During long steps you get elapsed time and the current stage about every 10 seconds. Counts show completed items and can stay the same while Drive retrieves a file.

With `publish --viewer-only --verify-scans`, the scan count covers ready originals in the selected cards. “Indexed” means the local reader is ready. Wait for “Published viewer index to” and a successful exit before using the destination. Drive sync can take longer.

If you press Ctrl+C during publication, rerun the same command with the same store and destination. It repeats the checks and reuses matching files. Leave the journal, lock file and destination files in place. Publication uses saved readings and makes no transcription requests.

Both `prepare` and `export` rebuild the reader archive and its collector search index alongside the staff reports. Use `prepare --viewer-only` or `export --viewer-only` to build only the partitioned archive in `local/exports/Field_notes_index/`. Use `publish --viewer-only --destination <private synced folder>` to build it and transfer the current reachable files into the destination's `Field_notes_index/` subfolder. Choose the synced Transcriptions folder or another reader-data folder separate from ordinary exports. The indexed publisher touches only its owned JSON files under the generated child, including when the destination is inside the scan tree. Both commands take an optional verified Drive mapping, note selection and original-byte check. Unchanged files keep their modification times. After an interruption, repeat the same publication command from the same store. A completed local publication can precede completion of Drive synchronization.

The website publisher reads the indexed archive at `Transcriptions/Field_notes_index/index.json` by default and accepts the local manifest via `--export`. The existing single-file working export remains an input to the website publisher's field-note JPEG staging command. The [Apps Script installation guide](../apps_script/viewer/README.md) and [migration guide](viewer-index.md) describe each reader format.
