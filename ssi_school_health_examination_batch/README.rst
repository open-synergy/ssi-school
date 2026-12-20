.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===================================
School Health Examination Batch
===================================


This module lets a homeroom be examined with one document. A batch names a
homeroom and a date; the *Generate Examinations* button creates one draft
health examination for every student with an open enrollment in that homeroom.
The values of each student are filled in from the batch, one student at a time,
and stay on the examination of the student.

The batch follows the usual approval workflow (Draft, Confirm, Approve, Done,
with Reject and Cancel) and is approved once for the whole homeroom:

* Confirming the batch confirms its draft examinations.
* Approving the batch finishes them all at once, which adds the measurements of
  every student to the history of the student's contact. An intermediate
  approval level settles none of them.
* Rejecting the batch rejects the examinations waiting for approval.
* Cancelling the batch cancels the examinations that are not cancelled yet, with
  the same reason. Cancelling a done batch is refused as a whole when the
  measurement of any student has changed since; the students concerned are
  named.
* Restarting the batch revives the examinations rejected or cancelled with it.

Generating again only adds the students that have no examination in the batch
yet, whatever its state, and never touches the values already filled in.
Students that are not examined can be removed while the batch and their
examination are drafts. The homeroom cannot change once examinations exist, and
the date of the batch is copied to the draft examinations.

The examinations of a batch are driven from the batch: confirm, approve,
reject, restart approval, finish, restart, reset the number, and delete (after
the batch is a draft no more) are refused on the examination itself. Only the
cancel stays available, so one student can be cancelled alone, before or after
the batch is done, without touching the other students. A student cancelled
alone is not revived when the batch is restarted; a new examination of that
student is created as an ordinary examination without batch.

Access follows the workflow groups (*Viewer*, *User*, *Validator*) and data
ownership groups of the batch. The *Viewer* and *User* groups of the batch imply
the ones of the examination, and every data ownership level of the batch implies
the same level of the examination; the *Validator* of the batch does not imply
the *Validator* of the examination. The *User* group can read the homeroom
master data of its companies, without the right to change it.


Work Instruction
=================

Student Health Examination Batch
----------------------------------

* `Create Student Health Examination Batch <docs/school_health_examination_batch/01-create.html>`_
* `Edit Student Health Examination Batch <docs/school_health_examination_batch/02-edit.html>`_
* `Delete Student Health Examination Batch <docs/school_health_examination_batch/03-delete.html>`_
* `Confirm Student Health Examination Batch <docs/school_health_examination_batch/04-confirm.html>`_
* `Approve Student Health Examination Batch <docs/school_health_examination_batch/05-approve.html>`_
* `Reject Student Health Examination Batch <docs/school_health_examination_batch/06-reject.html>`_
* `Cancel Student Health Examination Batch <docs/school_health_examination_batch/10-cancel.html>`_
* `Restart Student Health Examination Batch <docs/school_health_examination_batch/12-restart.html>`_
* `Reset Document Number — Student Health Examination Batch <docs/school_health_examination_batch/13-reset-number.html>`_
* `Restart Approval Process — Student Health Examination Batch <docs/school_health_examination_batch/14-restart-approval.html>`_
* `Reload Template Policy — Student Health Examination Batch <docs/school_health_examination_batch/16-reload-template-policy.html>`_
* `Generate Examinations — Student Health Examination Batch <docs/school_health_examination_batch/17-generate-examinations.html>`_

Student Health Examination
----------------------------

Examinations that belong to a batch.

* `Confirm Student Health Examination <docs/school_health_examination/04-confirm.html>`_
* `Approve Student Health Examination <docs/school_health_examination/05-approve.html>`_
* `Reject Student Health Examination <docs/school_health_examination/06-reject.html>`_
* `Restart Student Health Examination <docs/school_health_examination/12-restart.html>`_
* `Reset Document Number — Student Health Examination <docs/school_health_examination/13-reset-number.html>`_
* `Restart Approval Process — Student Health Examination <docs/school_health_examination/14-restart-approval.html>`_
* `Delete Student Health Examination <docs/school_health_examination/03-delete.html>`_
