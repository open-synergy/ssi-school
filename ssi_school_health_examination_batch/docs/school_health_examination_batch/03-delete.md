# Delete Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — User_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** Document number is still **/** (not yet generated).
- **Record:** The batch has no examination. Delete the examinations first (see
  `02-edit`), or the delete is refused.
- **Access:** User is in group _School Health Examination Batch — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Select one or more records to delete (check the checkbox).
3. Click **Action** > **Delete**.
4. Click **OK** to confirm.

## Post-Condition

- The selected records are permanently removed from the system.
