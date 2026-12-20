# Create Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** user in group _School Health Examination Batch — User_\
> **State:** `—` → `draft`\
> **Inline Actions:** `action_generate_examinations` (Generate Examinations)

## Pre-Condition

- **Data:** At least one open homeroom exists, with students whose enrollment is open.
- **Data:** At least one active Health Aspect exists, to be scored.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group (needed later by `04-confirm`).
- **Access:** User is in group _School Health Examination Batch — User_. The user does
  not need any right on the homeroom master data.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Homeroom** _(required)_: Select the homeroom whose students are examined.
   - **Date** _(required)_: Defaults to today. Change it to the day the examinations
     were carried out.
   - **Academic Year**, **Academic Term**, **Grade**, **Grade Class**: Automatically
     filled from the **Homeroom**.
4. Click **Save**.
5. Optionally click **Generate Examinations** on the **Examinations** tab to create the
   examination of every student at once (see `17-generate-examinations`).

## Post-Condition

- A new record is created in **Draft** status, with the document number **/**.
- The **Examinations** tab is empty until the examinations are generated.
