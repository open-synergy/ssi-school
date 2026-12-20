# Cancel Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — Validator_\
> **State:** `draft` | `confirm` | `reject` | `done` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval**, **Rejected**, or **Done**.
- **Record:** For a **Done** batch, no student's measurement has changed since: no newer
  measurement of the same kind has been added to the contact, and the lines created by
  the examination still equal it. Otherwise the cancel of the whole batch is refused,
  and the message names every student concerned. The other students can still be
  cancelled one by one, from their own examination.
- **Config:** An active `policy.template` grants `cancel_ok` for that state to the
  actor's group.
- **Access:** User is in group _School Health Examination Batch — Validator_.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Open the record to cancel.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**.
- Every examination that is not cancelled is cancelled with the same reason and is
  flagged as cancelled by the batch.
- Cancelling a **Done** batch removes exactly the measurement lines that its
  examinations added.
