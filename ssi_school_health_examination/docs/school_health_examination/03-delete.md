# Delete Student Health Examination

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_examination`\
> **Menu:** School > Student Activities > Student Health Examinations\
> **Actor:** user in group _School Health Examination — User_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** Document number is still **/** (not yet generated).
- **Record:** The examination has never been applied. An examination that was done once
  can never be deleted, even after it is cancelled and restarted.
- **Access:** User is in group _School Health Examination — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examinations** menu.
2. Select one or more records to delete (check the checkbox).
3. Click **Action** > **Delete**.
4. Click **OK** to confirm.

## Post-Condition

- The selected records are permanently removed from the system.
