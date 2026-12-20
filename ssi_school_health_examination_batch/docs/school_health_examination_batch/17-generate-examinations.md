# Generate Examinations — Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — User_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** The homeroom has students with an open enrollment.
- **Config:** An active `policy.template` grants `generate_examinations_ok` for state
  `draft` to the actor's group.
- **Access:** User is in group _School Health Examination Batch — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Open the record to fill in.
3. On the **Examinations** tab, click the **Generate Examinations** button.

## Post-Condition

- One draft examination is created for every student with an open enrollment in the
  homeroom who has no examination in this batch yet, whatever its state. It takes the
  **Date**, the company, and the responsible user of the batch, and one score per active
  aspect.
- Clicking the button again only adds the missing students. The values already filled in
  are left untouched, and a student cancelled alone does not get a second examination.
