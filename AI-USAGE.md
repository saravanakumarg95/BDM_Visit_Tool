# AI usage
Tool: Claude (chat). It profiled the CSVs, wrote the first version of the code and drafted these documents.

## Where the AI was wrong
Its first data check did not map `MDU` and `CBE` to Madurai and Coimbatore. It reported 9.7% of visits
as outside the BDM's territory; after the fix it was 4.8%. It was caught by listing the distinct town names.

## What I checked myself
TODO: write your own check here.
