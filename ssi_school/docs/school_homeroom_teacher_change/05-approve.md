# Approve Homeroom Teacher Change

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change`\
> **Menu:** School > Student Activities > Homeroom Teacher Changes\
> **Actor:** approver on the pending approval level\
> **State:** `confirm` → `done`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Record:** The Homeroom is still **On Progress** and its current teacher is the same
  as the Old Teacher shown on the document.
- **Config:** An active `policy.template` grants `approve_ok` to the actor's group.
- **Access:** User is registered as an approver on the approval level that is currently
  **pending**. When the template uses sequential approval, only the first unapproved
  level is pending.

## Flow

1. Open the **School > Student Activities > Homeroom Teacher Changes** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If all approval levels are fulfilled, status changes automatically to **Done**. The
  Homeroom teacher becomes the New Teacher, the open period of the Old Teacher in the
  **Homeroom Teacher History** tab is closed the day before the Effective Date, and a
  new period for the New Teacher starts on the Effective Date. A message is posted on
  the Homeroom. Once Done, the document is terminal and cannot be cancelled.
- If there are still pending approval levels, status remains **Waiting for Approval**
  and the next level becomes pending.

> **Note:** `school_homeroom_teacher_change` has no manual Finish button. The transition
> to **Done** always happens automatically as soon as the last approval level is
> fulfilled.
