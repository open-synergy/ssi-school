# Create Student Health Examination

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_examination`\
> **Menu:** School > Student Activities > Student Health Examinations\
> **Actor:** user in group _School Health Examination — User_\
> **State:** `—` → `draft`\
> **Inline Actions:** `action_load_aspects` (Load Aspects)

## Pre-Condition

- **Data:** The student has an active enrollment (status **On Progress**).
- **Data:** At least one active Health Aspect exists, to be scored.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group (needed later by `04-confirm`).
- **Access:** User is in group _School Health Examination — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examinations** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Student** _(required)_: Select the student to examine. A student without an
     active enrollment is rejected.
   - **Enrollment**: Automatically filled with the student's active enrollment when the
     student is selected. It does not follow later changes of the enrollment.
   - **Academic Year**, **Academic Term**, **Grade**, **Grade Class**, **Homeroom**:
     Automatically filled from the **Enrollment**.
   - **Date**: Defaults to today. Change it to the day the examination was carried out.
4. On the **Scores** tab, click **Load Aspects** to add one score per active aspect.
   Scores can also be added one by one with **Add a line**:
   - **Aspect** _(required)_: Select the aspect to score. An aspect can only be scored
     once per examination.
   - **Value**: For a choice aspect, select one of its values.
   - **Number**: For a numeric aspect, enter the number. Zero means "not measured".
5. Optionally open the **Note** tab and enter a **Note**.
6. Click **Save**.

## Post-Condition

- A new record is created in **Draft** status, with the document number **/**.
