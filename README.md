# Beat: a visit tool for BDMs

## Run
Needs Python 3.10+. Mac/Linux: `./run.sh`. Windows: `run.bat`.

## The one flow
Ranked outlet list → billing view → checklist by outlet type → outcome, collection, next order → owner code → save.
The Manager view lists what was saved.

## Ranking
`average monthly value x (1 + drop below average) x (0.5 + days since visit / 30, capped at 30 days)`.
This is a judgement call, not a tested model.

## Assumptions
- The latest data (July 2026) is the current period.
- A BDM's territory is the town of the same name.
- The checklists are my proposal. The brief gives none.
- There is no dues data, so the BDM types in the amount collected.

## Left out
- Real SMS: the code is shown on screen, so it proves nothing yet.
- Login, offline mode, route planning, maps, full dashboard.
- Quiet outlets with no billing are not ranked; search finds them.

## Next
Real SMS, offline saving, a reactivation list for quiet outlets, test with two BDMs.
