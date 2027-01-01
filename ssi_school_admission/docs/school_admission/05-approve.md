# Approve Admission

> **Module:** `ssi_school_admission`\
> **Model:** `school_admission`\
> **Menu:** School > Admission > Admissions\
> **Actor:** approver on the pending approval level\
> **State:** `confirm` → `open`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `approve_ok` to the actor's group.
- **Access:** User is registered as an approver on the approval level that is currently
  **pending**. When the template uses sequential approval, only the first unapproved
  level is pending.

## Flow

1. Open the **School > Admission > Admissions** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If all approval levels are fulfilled, status changes automatically to **On Progress**
  (there is no separate Start step — see note below). A `school_student` record is
  created for the applicant if one does not exist yet (shown in the **Result** tab) — a
  profile already created earlier through `22-create-student-profile` is reused — and
  all currently unlocked **Payment Terms**/details are locked.
- If there are still pending approval levels, status remains **Waiting for Approval**
  and the next level becomes pending.

> **Note:** `school_admission` inherits `mixin.transaction_open`, but\
> `_automatically_insert_open_button` is disabled and no manual Start button is rendered.\
> The transition to **On Progress** always happens automatically as soon as the last\
> approval level is fulfilled — there is no `07-start.md` for this model.
