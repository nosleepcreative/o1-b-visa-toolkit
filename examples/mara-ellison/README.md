# Example: Mara Ellison

A finished CV folder for a motion designer who doesn't exist. Use it to see how
the pieces fit together. Her projects, clients, awards, press and images are all
invented, and the pages marked "fictional example" are not evidence of anything.

| Look at | To see |
|---|---|
| `profile.yaml` and `projects/` | The details behind her CV |
| `04_Awards/251108_...` | An award filed with its proof |
| `05_Exhibition_Record/2509XX_...` | A festival selection, with stills of the work |
| `06_Commissions/24XXXX_...` | A client project and the letter confirming her role |
| `07_Bibliography/251202_...` | An article, filed with proof of how many people read it |
| `evidence/` | A new screenshot waiting to be checked and filed |
| `99_O1_Visa/` | A draft petition with mistakes planted in it, for testing the draft check |

Empty folders are places she hasn't filled yet. That is normal.

Some gaps are there on purpose, so you can see how the toolkit reports them: two
drafts to review, two outlets with no reach figures, and one interview waiting
for approval.

Build her CV and portfolio from the toolkit folder:

```bash
uv run scripts/o1.py cv examples/mara-ellison
uv run scripts/o1.py portfolio examples/mara-ellison
```

The results go to `examples/mara-ellison/out/`.
