# Cancel Student Health Examination

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_examination`\
> **Menu:** School > Student Activities > Student Health Examinations\
> **Actor:** user in group _School Health Examination — Validator_\
> **State:** `draft` | `confirm` | `reject` | `done` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **Waiting for Approval**, **Rejected**, or **Done**.
- **Record:** For a **Done** examination, no newer measurement of the same kind has been
  added to the student's contact since (a later line, or a line with the same date and a
  higher sequence), and the date and value of the lines created by the examination still
  equal the examination. Otherwise the cancel is refused, and the message names the
  student.
- **Config:** An active `policy.template` grants `cancel_ok` for that state to the
  actor's group.
- **Access:** User is in group _School Health Examination — Validator_.

## Flow

1. Open the **School > Student Activities > Student Health Examinations** menu.
2. Open the record to cancel.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Cancellation Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**.
- Cancelling a **Done** examination removes exactly the measurement lines that the
  examination added; earlier history lines and the lines of other examinations stay. The
  examination stays flagged as **Applied**, so it can never be deleted.
- Cancelling from any other status does not touch the measurement history.
