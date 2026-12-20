# Deactivate Health Aspect

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_aspect`\
> **Menu:** School > Configuration > Health > Health Aspects\
> **Actor:** user in group `Health Aspect`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The record is currently active.
- **Access:** User is in group `Health Aspect`.

## Flow

1. Open the **School > Configuration > Health > Health Aspects** menu.
2. Select one or more records to deactivate (check the checkbox).
3. Click **Action** > **Archive**.
4. Click **OK** to confirm.

## Post-Condition

- The records are archived and no longer appear in the default list view.
- **Load Aspects** no longer offers an archived aspect.
- Examinations that already scored the aspect can still be viewed.
