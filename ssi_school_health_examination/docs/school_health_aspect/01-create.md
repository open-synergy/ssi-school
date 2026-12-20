# Create Health Aspect

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_aspect`\
> **Menu:** School > Configuration > Health > Health Aspects\
> **Actor:** user in group `Health Aspect`\
> **Inline Actions:** `action_generate_code` (Generate Code)

## Pre-Condition

- **Access:** User is in group `Health Aspect`.
- **Data:** For a numeric aspect linked to a body measurement, no other active aspect is
  linked to the same measurement.

## Flow

1. Open the **School > Configuration > Health > Health Aspects** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name** _(required)_: Enter the name of the aspect (e.g. "Hearing").
   - **Code** _(required)_: Enter a unique code, or enter **/** to assign it later using
     **Generate Code**.
   - **Sequence**: Automatically defaulted to **10**. Lower values appear first.
   - **Value Type** _(required)_: Defaults to **Choice**. Select **Numeric** for an
     aspect scored by a number.
   - **Unit Label**: Only for a numeric aspect. Enter the unit shown next to the number
     (e.g. "cm").
   - **Body Measurement**: Only for a numeric aspect. Select the measurement history
     that receives the number when an examination is done (**Height (cm)**, **Weight
     (kg)**, or **Head Circumference (cm)**), or leave it empty.
4. On the **Values** tab (Choice aspects only), click **Add a line** for each value the
   aspect can be scored with:
   - **Sequence**: Drag the handle to change the display order.
   - **Name** _(required)_: Enter the value (e.g. "Normal"). Names are unique within the
     aspect.
5. Click **Generate Code** in the header to automatically assign a code from the
   `sequence.template` configured for `school_health_aspect`, if the Code is still
   **/**. This requires an active `sequence.template` for this model.
6. Click **Save**.

## Post-Condition

- A new aspect is created and active.
- The aspect is offered by **Load Aspects** on every draft Student Health Examination.
- A numeric aspect linked to a body measurement feeds that history when an examination
  is done.
