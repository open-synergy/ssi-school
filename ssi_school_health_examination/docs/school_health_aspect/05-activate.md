# Activate Health Aspect

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_aspect`\
> **Menu:** School > Configuration > Health > Health Aspects\
> **Actor:** user in group `Health Aspect`\
> **Active:** `false` → `true`\
> **Requires:** `04-deactivate`

## Pre-Condition

- **Record:** The record is currently archived.
- **Access:** User is in group `Health Aspect`.
- **Data:** For an aspect linked to a body measurement, no other active aspect is linked
  to the same measurement.

## Flow

1. Open the **School > Configuration > Health > Health Aspects** menu.
2. Enable the **Archived** filter in the search bar.
3. Select one or more records to reactivate (check the checkbox).
4. Click **Action** > **Unarchive**.
5. Click **OK** to confirm.

## Post-Condition

- The records are restored and appear again in the default list view.
- **Load Aspects** offers the aspect again.
