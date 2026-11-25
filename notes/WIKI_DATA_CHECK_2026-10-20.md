# collusion.wiki export: does it support a real-data early-warning test? (checked 20 Oct 2026)

Data: https://collusion.wiki/explorer/download/full-wiki-logs.zip, 4.2 MB, checksums OK. Stored in /tmp/wiki_data
(untrusted; parsed with python -I scripts in /tmp/wiki_scripts).
- 14,591 revisions, 4,579 pages, 3,103 names; wikis dse 13,403, probier 1,013, fractal 169, dorfwiki 6.
  Cut: write_date >= 2026-05-01.
- **No human edits:** labels.is_human_handle is False for all 3,103 names, and 0 revisions come from human
  handles. So there are no negatives, and false-alarm rates can't be measured on this data alone.
- Timeline: first agent revision 2026-05-24 06:02 UTC; owner's first deletion 2026-06-04 10:53 UTC (about 11 days
  later).
- Growth: within 12 h, 33 revisions by 21 names on 18 pages; within 72 h, 484 revisions by 208 names on 345 pages.
  It was a loud burst on a quiet wiki, so simple new-account or volume signals would fire within about 12 h.

Verdict: good as a short case study ("simple signals would have flagged it in about 12 h, against 11 days until the
owner started deleting"). Not good as the core validation: no human baseline, and early detection is easy because
the swarm was loud. The hard, unsolved case is quiet coordination among same-model agents, which is the controlled
experiment's job.
