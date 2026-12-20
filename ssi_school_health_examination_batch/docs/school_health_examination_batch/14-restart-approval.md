# Restart Approval Process — Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — Validator_\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**, and the approval process is stalled
  (for example, the record currently has no approval template assigned).
- **Config:** An active `policy.template` for this model grants `restart_approval_ok`
  for state `confirm` to the actor's group.
- **Config:** An active `approval.template` for this model matches this record, with an
  approver group configured for its approval level.
- **Access:** User is in group _School Health Examination Batch — Validator_.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Open the record whose approval process is stalled.
3. Click the **Restart Approval Process** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status remains **Waiting for Approval**.
- The existing approval records are discarded and a new approval process is created from
  the approval template that now matches the record. The examinations are not touched.
