# Edit Student

> **Module:** `ssi_school_health_examination`\
> **Extends:** ssi_school — model `school_student`, aksi `02-edit`

## Additional Pre-Condition

- **Access:** User is in group `Student Health` or group
  `Student Health - Homeroom Teacher` to see the **Health** tab.

## Additional Fields

The **Health** tab gains a **Health Examinations** list, visible to users in group
_School Health Examination — Viewer_ and to group `Student Health - Homeroom Teacher`.
It is read-only: examinations are created from the **Student Health Examinations** menu.

The **Heights**, **Weights**, and **Head Circumferences** lists are read-only. No line
can be added, changed, or removed from the student form, by any user: the lines are
added by an approved Student Health Examination.

## Additional Post-Condition

- **Height (cm)**, **Weight (kg)**, and **Head Circumference (cm)** only change when a
  Student Health Examination is done or cancelled.
