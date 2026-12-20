# Edit Student Health Examination

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_examination`\
> **Menu:** School > Student Activities > Student Health Examinations\
> **Actor:** user in group _School Health Examination — User_\
> **Requires:** `01-create`\
> **Inline Actions:** `action_load_aspects` (Load Aspects)

## Pre-Condition

- **Record:** Status is **Draft**. The content of an examination (date, student, scores,
  note) can only change in draft.
- **Access:** User is in group _School Health Examination — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examinations** menu.
2. Find and open the record to edit.
3. Click the **Edit** button.
4. Change the required fields. On the **Scores** tab, click **Load Aspects** to add the
   aspects that are not scored yet; scores that are already filled in are kept.
5. Open the **Note** tab to change the **Note**.
6. Click **Save**.

## Post-Condition

- The record is updated with the new values.
