# Deactivate Homeroom Teacher Change Reason

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change_reason`\
> **Menu:** School > Configuration > Homeroom > Homeroom Teacher Change Reasons\
> **Actor:** user in group `Homeroom Teacher Change Reason`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The record is currently active.
- **Access:** User is in group `Homeroom Teacher Change Reason`.

## Flow

1. Open the **School > Configuration > Homeroom > Homeroom Teacher Change Reasons**
   menu.
2. Select one or more records to deactivate (check the checkbox).
3. Click **Action** > **Archive**.
4. Click **OK** to confirm.

## Post-Condition

- The records are archived and no longer appear in the default list view.
- Deactivated Homeroom Teacher Change Reasons cannot be selected in new Homeroom Teacher
  Change documents.
- Records that already use this Homeroom Teacher Change Reason can still be viewed.
