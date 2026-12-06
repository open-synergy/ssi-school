# Create Recruitment Duration

> **Module:** `ssi_school_hr_recruitment`\
> **Extends:** ssi_hr_recruitment — model `recruitment_reason_duration`, aksi `01-create`

## Additional Fields

When this module is installed, the create form gains one field after **Job Grade**:

- **Teacher**: Check it to make the duration apply to vacancies of teacher job
  positions. Leave it unchecked to apply the duration to the other vacancies. Defaults
  to unchecked. The reason category, job grade and teacher flag together identify the
  row: a teacher row and a non teacher row may share the same reason category and job
  grade, but two rows with the same teacher flag may not. A vacancy of a teacher job
  only uses a teacher row; there is no fallback to a non teacher row.

The **Recruitment Durations** list shows the **Teacher** column, and its search view
gains the **Teacher** and **Non Teacher** filters.
