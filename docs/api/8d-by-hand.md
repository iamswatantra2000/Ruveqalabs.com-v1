# API: an 8D with no plant data

Additions to `/ncrs`. Everything here needs the same role as the step it belongs to.

| Call | Adds |
|---|---|
| `POST /ncrs`, `PUT /ncrs/{id}` | `by_hand`, `unit_kind` (`serial` or `lot`), `lots: [{number, pieces}]`. With `by_hand` and `serial`, `serials` is used as before |
| `GET /ncrs/{id}` | `by_hand`, `unit_kind`, `units: [{number, pieces}]`, `changes: [...]`, `entered_by: {"D3": "QE07"}` |
| `POST /ncrs/{id}/containment` | `listed: {units: [{number, pieces, place}], reason}`; `place` is `stock`, `customer` or `scrapped` |
| `POST /ncrs/{id}/changes` | `{kind, started_at, before?, after, equipment_id?, reference?}`: what changed |
| `POST /ncrs/{id}/changes/{change_id}/decision` | `{cause: bool, why?}`; `why` is needed when it is the cause |
| `POST /ncrs/{id}/changes/{change_id}/withdraw` | takes a wrong entry back; the row stays in the database |

`returned` on an NCR counts pieces, so one lot with 14 pieces back is 14.

## Refusals
| Code | When |
|---|---|
| 409 `in_plant_data` | every typed serial or lot is in the plant data, so it has to be traced |
| 422 `listed_twice` | a lot is typed twice, or twice in the same place |
| 422 `returned_missing` | a returned number isn't in the blocked list, or has fewer pieces than came back |
| 422 `pieces_needed` | a returned lot has no piece count when the investigation starts |
| 422 `reason_needed` | the picked run misses some affected parts (`missing`) and `reason` is empty |
| 422 `mixed_kinds` | one NCR has both serials and lots |
| 409 `by_hand` | ranking causes on an NCR that has no plant data |
