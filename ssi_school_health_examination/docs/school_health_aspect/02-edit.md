# Edit Health Aspect

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_aspect`\
> **Menu:** School > Configuration > Health > Health Aspects\
> **Actor:** user in group `Health Aspect`\
> **Requires:** `01-create`\
> **Inline Actions:** `action_generate_code` (Generate Code), `action_reset_code` (Reset
> code)

## Pre-Condition

- **Access:** User is in group `Health Aspect`.

## Flow

1. Open the **School > Configuration > Health > Health Aspects** menu.
2. Find and open the record to edit.
3. Click the **Edit** button.
4. Change the required fields (Name, Code, Sequence, Value Type, Unit Label, Body
   Measurement, Values).
5. Click **Generate Code** in the header to assign a code from the configured
   `sequence.template`, if the Code field is still **/**.
6. Click **Save**.
7. To make the record eligible for **Generate Code** again, go back to the list, select
   the record's checkbox, click **Reset code** in the header, then click **OK** to
   confirm. This resets the Code field back to **/**.

## Post-Condition

- The record is updated with the new values.
- Examinations that already scored the aspect keep their scores.
