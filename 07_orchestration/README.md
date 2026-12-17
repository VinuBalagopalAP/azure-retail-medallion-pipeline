# Orchestration (ADF)

Run the whole flow from one ADF pipeline.

**Status:** not started

## Steps

- [ ] Linked service `ls_databricks`
- [ ] Master pipeline: Copy activities, then Notebook `nb_silver`, then Notebook `nb_gold` (on-success arrows)
- [ ] Debug, publish, add a daily schedule trigger

## Check

Expected: all activities green.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
