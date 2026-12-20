# Confirm Student Health Examination

> **Module:** `ssi_school_health_examination_batch`\
> **Extends:** ssi_school_health_examination — model `school_health_examination`, aksi `04-confirm`

## Modified Validation

- Confirm is refused on an examination that belongs to a batch. The **Confirm** button
  is not shown on it: confirm the batch instead, which confirms every draft examination
  of the batch.
