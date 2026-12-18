# Reject Homeroom Teacher Change

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change`\
> **Menu:** School > Student Activities > Homeroom Teacher Changes\
> **Actor:** approver on the pending approval level\
> **State:** `confirm` → `reject`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `policy.template` grants `reject_ok` to the actor's group.
- **Access:** User is registered as an approver on the approval level that is currently
  pending.

## Flow

1. Open the **School > Student Activities > Homeroom Teacher Changes** menu.
2. Open the record to reject.
3. Click the **Reject** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Rejected**.
