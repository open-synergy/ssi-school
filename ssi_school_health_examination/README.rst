.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=============================
School Health Examination
=============================


This module records periodic health examinations of students. An examination
is a dated document per student; it holds one score per assessed aspect such as
teeth, eyes, ears, mouth, nose, skin, limbs, height, weight, and head
circumference.

Aspects are master data. A *choice* aspect is scored by one of its values (the
bundled aspects offer *Good*, *Fair*, and *Poor*); a *numeric* aspect is scored
by a number. A numeric aspect can be linked to a body measurement (height,
weight, or head circumference), with at most one active aspect per measurement.

The *Load Aspects* button of a draft examination adds one score for every
active aspect that is not scored yet, without touching the scores already
filled in. An examination cannot be confirmed when no value is filled in.

The examination follows the approval workflow: Draft, Confirm, Approve, Done.
When it is done, every score linked to a body measurement with a number greater
than zero adds one dated line to the matching history (height, weight, or head
circumference) of the student's contact. A number of zero means that the aspect
was not measured. Cancelling a done examination takes those lines back, unless
a newer measurement of the same kind has been added since, or one of the lines
has been changed. An examination that has been applied can never be deleted.

Height, weight, and head circumference lines can no longer be added, changed,
or deleted directly, by any user and on any contact. They only change through
an approved health examination. Lines recorded before this module was installed
are kept untouched, and the three lists are read-only on the contact and on the
student *Health* tab.

``school_student._get_health_examination(academic_term)`` returns the latest
done examination of a student in an academic term, for other modules to use.

Access follows the usual workflow groups (*Viewer*, *User*, *Validator*) and
data ownership groups of the examination. None of these groups can edit the
measurements of a contact on its own. The *Student Health - Homeroom Teacher*
group reads the examinations of the students in the homeroom the user teaches.
Aspects are maintained by the *Health Aspect* group.


Work Instruction
=================

Health Aspect
-------------

* `Create Health Aspect <docs/school_health_aspect/01-create.html>`_
* `Edit Health Aspect <docs/school_health_aspect/02-edit.html>`_
* `Delete Health Aspect <docs/school_health_aspect/03-delete.html>`_
* `Deactivate Health Aspect <docs/school_health_aspect/04-deactivate.html>`_
* `Activate Health Aspect <docs/school_health_aspect/05-activate.html>`_
* `Print Health Aspect <docs/school_health_aspect/06-print.html>`_

Student Health Examination
--------------------------

* `Create Student Health Examination <docs/school_health_examination/01-create.html>`_
* `Edit Student Health Examination <docs/school_health_examination/02-edit.html>`_
* `Delete Student Health Examination <docs/school_health_examination/03-delete.html>`_
* `Confirm Student Health Examination <docs/school_health_examination/04-confirm.html>`_
* `Approve Student Health Examination <docs/school_health_examination/05-approve.html>`_
* `Reject Student Health Examination <docs/school_health_examination/06-reject.html>`_
* `Cancel Student Health Examination <docs/school_health_examination/10-cancel.html>`_
* `Restart Student Health Examination <docs/school_health_examination/12-restart.html>`_
* `Reset Document Number <docs/school_health_examination/13-reset-number.html>`_
* `Restart Approval <docs/school_health_examination/14-restart-approval.html>`_
* `Print Student Health Examination <docs/school_health_examination/15-print.html>`_
* `Reload Template Policy <docs/school_health_examination/16-reload-template-policy.html>`_
* `Load Aspects <docs/school_health_examination/17-load-aspects.html>`_

Student
-------

* `Edit Student <docs/school_student/02-edit.html>`_

Contact
-------

* `Create Contact <docs/res_partner/01-create.html>`_

Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-school
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *School Health Examination*
6.  Install the module

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-school/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smash it by providing detailed and welcomed feedback.


Credits
=======

Contributors
------------

* Andhitia Rama <andhitia.r@gmail.com>

Maintainer
----------

.. image:: https://simetri-sinergi.id/logo.png
   :alt: PT. Simetri Sinergi Indonesia
   :target: https://simetri-sinergi.id

This module is maintained by the PT. Simetri Sinergi Indonesia.
