# Restart Student Health Examination

> **Module:** `ssi_school_health_examination_batch`\
> **Extends:** ssi_school_health_examination — model `school_health_examination`, aksi `12-restart`

## Modified Validation

- Restart is refused on an examination that belongs to a batch, including an examination
  that was cancelled alone. The **Restart** button is not shown on it: restart the batch
  instead, which revives the examinations rejected or cancelled with it. An examination
  cancelled alone is not revived.
