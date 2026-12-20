# Approve Student Health Examination

> **Module:** `ssi_school_health_examination_batch`\
> **Extends:** ssi_school_health_examination — model `school_health_examination`, aksi `05-approve`

## Modified Validation

- Approve is refused on an examination that belongs to a batch. The **Approve** button
  is not shown on it: approve the batch instead, which finishes every examination of the
  batch once the last approval level is fulfilled. An examination of a batch has no
  approval record of its own.
