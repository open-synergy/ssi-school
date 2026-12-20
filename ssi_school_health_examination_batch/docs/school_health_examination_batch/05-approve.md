# Approve Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** approver on the pending approval level\
> **State:** `confirm` → `done`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `approve_ok` to the actor's group.
- **Access:** User is registered as an approver on the approval level that is currently
  **pending**.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If all approval levels are fulfilled, status changes automatically to **Done** and the
  batch receives its number.
- Every examination waiting for approval is finished at the same time, which adds the
  measurements of every student to the history of the student's contact. The cancelled
  examinations are left as they are.
- If there are still pending approval levels, status remains **Waiting for Approval**
  and no examination changes.

> **Note:** The batch has no manual Finish button. The transition to **Done** always
> happens automatically as soon as the last approval level is fulfilled, and it cannot
> be called on its own.
