# Edit Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — User_\
> **Requires:** `01-create`\
> **Inline Actions:** `action_generate_examinations` (Generate Examinations), `action_load_aspects`
> (Load Aspects)

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** To add a note, the examinations have been generated (see
  `17-generate-examinations`).
- **Access:** User is in group _School Health Examination Batch — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Find and open the record to edit.
3. Click the **Edit** button.
4. Change the **Date** if needed. The **Homeroom** can only change while the batch has
   no examination.
5. On the **Examinations** tab, click **Generate Examinations** to add the students that
   have no examination yet.
6. Complete the examination of a student:
   1. Click the row of a student to open the examination.
   2. On the **Scores** tab, click **Load Aspects** to add the aspects that are not
      scored yet.
   3. Open the **Note** tab and enter a **Note**.
   4. Click **Save** on the dialog of the student.
7. Remove the students that are not examined: click the delete icon at the end of their
   row. Only draft examinations can be removed.
8. Click **Save**.

## Post-Condition

- The record is updated with the new values.
- The note is stored on the examination of the student, not on the batch. The scores are
  filled in on the examination itself (see the examination's own work instructions).
- A new **Date** is copied to the draft examinations of the batch.
