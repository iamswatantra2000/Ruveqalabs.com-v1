# Customer form, photos and 5-Why

## Files
| Route | Gives |
|---|---|
| `GET /ncrs/{id}/report.pdf` | the 8D as a PDF |
| `GET /ncrs/{id}/report.docx` | the same 8D, editable |
| `GET /ncrs/{id}/customer-form.docx` | the 8D in a customer's Word form |

## Photos
| Route | Does |
|---|---|
| `POST /ncrs/{id}/photos` | multipart `section` (D2, D3, D4, D6), `caption` (3 to 200 characters), `file` (JPEG, PNG or WebP, 15 MB). Returns the NCR |
| `GET /ncrs/{id}/photos/{photo_id}` | the picture, always a JPEG |
| `DELETE /ncrs/{id}/photos/{photo_id}` | deletes the picture for good |

D2 to D4 take photos until the 8D is sent. D6 takes them once it is approved. An NCR holds 12.
Errors: 409 `wrong_step`, 409 `photos_full`, 413 `file_too_large`, 422 `not_a_photo`, 422 `photo_too_big`.

## 5-Why
`PUT /ncrs/{id}/report/D4` takes `whys: [{ part: "occurrence" | "escape", why, because }]`, the whole list.
Leave it out to keep it. `report.D4` returns `body` (the text), `whys` (each with `cites`) and `text` (both).

## Making a customer's own form work
Take their Word file and type these fields where the answers go. No code changes. Today the app fills one
form, `backend/app/modules/eightd/forms/customer_8d.docx`.

| Fields | Where |
|---|---|
| `{{ncr}}` `{{title}}` `{{customer}}` `{{complaint}}` `{{part}}` `{{defect}}` `{{plant}}` `{{line}}` `{{opened}}` `{{due}}` `{{returned}}` `{{suspect}}` | anywhere |
| `{{D1}}` to `{{D8}}` | anywhere |
| `{{written_by}}` `{{written_on}}`, and the same with `approved` and `closed` | anywhere |
| `{{why.n}}` `{{why.why}}` `{{why.because}}`, and the same with `escape` | one table row; it repeats |
| `{{action.n}}` `.kind` `.title` `.owner` `.due` `.check` `.result` `.done` | one table row; it repeats |
| `{{photos.D2}}` `{{photos.D3}}` `{{photos.D4}}` `{{photos.D6}}` | alone in a paragraph |

A field the app doesn't know stays visible in the file, so a typing mistake is easy to see.
