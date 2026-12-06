# Configure Teacher Job Families

> **Module:** `ssi_school`\
> **Model:** `res.config.settings`\
> **Menu:** School > Configuration > Settings\
> **Actor:** user in group `Settings` (`base.group_system`)

This module adds a **School** section to the General Settings screen. It lets an
administrator choose which job families are teacher job families for the company. Every
job position of that company whose job family level belongs to one of the chosen job
families is then flagged **Is Teacher** automatically.

## Pre-Condition

- **Access:** User is in group `Settings` (`base.group_system`).
- **Data:** At least one Job Family already exists (Employees > Configuration > Job
  Family).
- **Record:** The company to configure is selected as the current company.

## Flow

1. Open the menu **School > Configuration > Settings**.
2. The General Settings screen opens, scrolled to the **School** section.
3. In the **Teacher Configuration** block, click the **Teacher Job Families** field and
   select a job family. Repeat to select more than one job family.
4. Click **Save**. The Settings page is rebuilt and returns to the General Settings tab.
5. Click the **School** tab in the left panel to open the School section again.

## Post-Condition

- The settings are saved.
- The selected job families appear in **Teacher Job Families**.
- Job positions of the company whose job family level belongs to a selected job family
  have **Is Teacher** checked; all other job positions of the company have it unchecked.
- Removing a job family from the field and saving unchecks **Is Teacher** on the job
  positions that no longer match.
