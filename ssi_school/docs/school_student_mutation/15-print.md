# Print Student Class Mutation

> **Module:** `ssi_school`\
> **Model:** `school_student_mutation`\
> **Menu:** School > Student Activities > Student Class Mutations\
> **Actor:** user in group `Student Class Mutation — Viewer`\
> **Requires:** `01-create`

## Pre-Condition

- **Config:** At least one `print_document_type` (with a linked report for
  `school_student_mutation`) is configured, so a report is available to select in
  step 4.
- **Access:** User is in group _Student Class Mutation — Viewer_.

## Flow

1. Open the **School > Student Activities > Student Class Mutations** menu.
2. Open the record to print.
3. Click **Print** in the header.
4. In the **Select Report To Print** wizard, select a **Type** (optional filter) and the
   **Report Template** to generate.
5. Click **Print**.

## Post-Condition

- The selected report is generated and opened/downloaded.
