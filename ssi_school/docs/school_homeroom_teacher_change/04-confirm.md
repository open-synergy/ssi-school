# Confirm Homeroom Teacher Change

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change`\
> **Menu:** School > Student Activities > Homeroom Teacher Changes\
> **Actor:** user in group _Homeroom Teacher Change — User_\
> **State:** `draft` → `confirm`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** The Homeroom is still **On Progress**.
- **Record:** No other Draft or Waiting for Approval document exists for the same
  Homeroom.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group.
- **Config:** An active `approval.template` for this model matches this record and has
  at least one approver level.
- **Config:** An active `sequence.template` exists for this model.
- **Access:** User is in group _Homeroom Teacher Change — User_.

## Flow

1. Open the **School > Student Activities > Homeroom Teacher Changes** menu.
2. Open the record to confirm.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**.
- Approval records are created for each approver level defined by the approval template.
