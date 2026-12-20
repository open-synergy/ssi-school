# Confirm Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — User_\
> **State:** `draft` → `confirm`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** The batch has at least one examination that is not cancelled.
- **Record:** Every draft examination has at least one value, and at most one filled
  score feeds each body measurement (height, weight, head circumference). The message
  names all the students that fail at once.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group.
- **Config:** An active `approval.template` for this model matches this record and has
  at least one approver level.
- **Config:** An active `sequence.template` exists for this model.
- **Access:** User is in group _School Health Examination Batch — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Open the record to confirm.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**.
- Approval records are created for each approver level, on the batch only.
- Every draft examination of the batch takes the **Date** of the batch and is confirmed
  too. The examinations create no approval record of their own.
