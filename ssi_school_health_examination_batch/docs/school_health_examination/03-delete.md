# Delete Student Health Examination

> **Module:** `ssi_school_health_examination_batch`\
> **Extends:** ssi_school_health_examination — model `school_health_examination`, aksi `03-delete`

## Modified Validation

- Delete is refused on an examination that belongs to a batch, unless **both** the
  examination and its batch are in **Draft**. Once the batch is confirmed, cancel the
  examination instead.
- Deleting a draft examination of a draft batch removes the student from the batch;
  generating again would create the examination of that student anew.
