# Activate Homeroom Teacher Change Reason

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change_reason`\
> **Menu:** School > Configuration > Homeroom > Homeroom Teacher Change Reasons\
> **Actor:** user in group `Homeroom Teacher Change Reason`\
> **Active:** `false` → `true`\
> **Requires:** `04-deactivate`

## Pre-Condition

- **Record:** The record is currently archived.
- **Access:** User is in group `Homeroom Teacher Change Reason`.

## Flow

1. Open the **School > Configuration > Homeroom > Homeroom Teacher Change Reasons**
   menu.
2. Enable the **Archived** filter in the search bar.
3. Select one or more records to reactivate (check the checkbox).
4. Click **Action** > **Unarchive**.
5. Click **OK** to confirm.

## Post-Condition

- The records are restored and appear again in the default list view.
- The records can be selected again in new Homeroom Teacher Change documents.
