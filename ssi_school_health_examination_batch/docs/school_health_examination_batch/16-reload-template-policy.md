# Reload Template Policy — Student Health Examination Batch

> **Module:** `ssi_school_health_examination_batch`\
> **Model:** `school_health_examination_batch`\
> **Menu:** School > Student Activities > Student Health Examination Batches\
> **Actor:** administrator in group _Settings / Technical Settings_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** None — usable regardless of status.
- **Config:** At least one active `policy.template` exists for this model.
- **Access:** User is in group _Settings / Technical Settings_ (`base.group_system`).
  The **Policies** tab that contains this button is only visible to this group.

## Flow

1. Open the **School > Student Activities > Student Health Examination Batches** menu.
2. Open the record whose assigned policy template should be re-evaluated.
3. On the **Policies** tab, click **Reload Template Policy**.

## Post-Condition

- **Policy Template** is recomputed and re-assigned to the highest-sequence
  `policy.template` for this model whose condition currently matches the record. This
  may change which action buttons and policy fields are granted, without changing the
  record's status.
