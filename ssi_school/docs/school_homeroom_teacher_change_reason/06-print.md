# Print Homeroom Teacher Change Reason

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change_reason`\
> **Menu:** School > Configuration > Homeroom > Homeroom Teacher Change Reasons\
> **Actor:** user in group `Homeroom Teacher Change Reason`\
> **Requires:** `01-create`

## Pre-Condition

- **Config:** At least one `print_document_type` (with a linked report for
  `school_homeroom_teacher_change_reason`) is configured, so a report is available to
  select in step 4.
- **Access:** User is in group `Homeroom Teacher Change Reason`.

## Flow

1. Open the **School > Configuration > Homeroom > Homeroom Teacher Change Reasons**
   menu.
2. Open the record to print.
3. Click **Print** in the header.
4. In the **Select Report To Print** wizard, select a **Type** (optional filter) and the
   **Report Template** to generate.
5. Click **Print**.

## Post-Condition

- The selected report is generated and opened/downloaded.
