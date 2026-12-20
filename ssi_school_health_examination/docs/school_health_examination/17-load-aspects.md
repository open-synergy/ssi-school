# Load Aspects — Student Health Examination

> **Module:** `ssi_school_health_examination`\
> **Model:** `school_health_examination`\
> **Menu:** School > Student Activities > Student Health Examinations\
> **Actor:** user in group _School Health Examination — User_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Data:** At least one active Health Aspect exists that the examination does not score
  yet.
- **Access:** User is in group _School Health Examination — User_.

## Flow

1. Open the **School > Student Activities > Student Health Examinations** menu.
2. Open the record to fill in.
3. On the **Scores** tab, click the **Load Aspects** button.

## Post-Condition

- One score is added for every active aspect that is not scored yet, in the order of the
  aspects. Scores that already exist, with their values, are left untouched.
- Clicking the button again only adds aspects created since.
