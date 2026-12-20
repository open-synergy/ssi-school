# Approve Student Health Examination

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_examination`\
> **Menu:** School > Student Activities > Student Health Examinations\
> **Actor:** approver on the pending approval level\
> **State:** `confirm` → `done`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `approve_ok` to the actor's group.
- **Access:** User is registered as an approver on the approval level that is currently
  **pending**.

## Flow

1. Open the **School > Student Activities > Student Health Examinations** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If all approval levels are fulfilled, status changes automatically to **Done**, the
  document receives its number, and it is flagged as **Applied**.
- For every score linked to a body measurement with a number greater than zero, one line
  is added to the matching history (height, weight, or head circumference) of the
  student's contact, dated with the examination **Date**. A number of zero is not
  applied. The student's latest height, weight, and head circumference follow the newest
  line.
- If there are still pending approval levels, status remains **Waiting for Approval**.

> **Note:** `school_health_examination` has no manual Finish button
> (`_automatically_insert_done_button` is disabled). The transition to **Done** always
> happens automatically as soon as the last approval level is fulfilled — there is no
> `07-start.md` or `09-finish.md` for this model. The finish step cannot be called on
> its own: it is refused unless the document is waiting for approval and every approval
> level is approved.
