# Create Homeroom Teacher Change Reason

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change_reason`\
> **Menu:** School > Configuration > Homeroom > Homeroom Teacher Change Reasons\
> **Actor:** user in group `Homeroom Teacher Change Reason`\
> **Inline Actions:** `action_generate_code` (Generate Code)

## Pre-Condition

- **Access:** User is in group `Homeroom Teacher Change Reason`.

## Flow

1. Open the **School > Configuration > Homeroom > Homeroom Teacher Change Reasons**
   menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the reason (e.g. "Resignation",
     "Transfer").
   - **Code** _(required)_: Enter a unique code identifying this reason, or enter **/**
     to assign it later using **Generate Code**.
4. Click **Generate Code** in the header to automatically assign a code from the
   `sequence.template` configured for `school_homeroom_teacher_change_reason`. This
   requires an active `sequence.template` for this model; without one, the action fails
   with an error. You may also leave the Code field as **/** or type a code manually.
5. Click **Save**.

## Post-Condition

- A new Homeroom Teacher Change Reason record is created and active.
- The new reason becomes selectable from the **Reason** field of a Homeroom Teacher
  Change document.
