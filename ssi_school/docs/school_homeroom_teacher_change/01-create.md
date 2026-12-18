# Create Homeroom Teacher Change

> **Module:** `ssi_school`\
> **Model:** `school_homeroom_teacher_change`\
> **Menu:** School > Student Activities > Homeroom Teacher Changes\
> **Actor:** user in group _Homeroom Teacher Change — User_\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** A Homeroom exists in status **On Progress**. It may or may not have a
  homeroom teacher yet; an empty teacher means this is the first assignment.
- **Data:** The Teacher who will become the new homeroom teacher exists.
- **Data:** A Homeroom Teacher Change Reason exists (optional to select).
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group (needed later by `04-confirm`).
- **Access:** User is in group _Homeroom Teacher Change — User_.

## Flow

1. Open the **School > Student Activities > Homeroom Teacher Changes** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Homeroom** _(required)_: Select the Homeroom whose teacher is changing. Only
     Homerooms in status **On Progress** can be selected.
   - **Old Teacher**: Automatically filled with the current homeroom teacher of the
     selected Homeroom. Empty when the Homeroom has no teacher yet.
   - **New Teacher** _(required)_: Select the Teacher who takes over. It must differ
     from the Old Teacher.
   - **Effective Date** _(required)_: Select the date the new teacher takes over. It
     cannot be in the future, cannot be before the start of the Academic Term, and must
     be later than the start date of the current teacher period.
   - **Reason**: Select the reason of the change.
   - **Notes**: Optional explanation.
   - **Date**: Defaults to today's date. Change if needed.
4. Click **Save**.

## Post-Condition

- A new record is created in **Draft** status.
- Only one Draft or Waiting for Approval document can exist for the same Homeroom.
