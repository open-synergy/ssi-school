.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=======================
School + HR Recruitment
=======================

Glue module that separates the recruitment duration of teacher and non teacher
vacancies. It adds a **Teacher** flag to the recruitment durations of
``ssi_hr_recruitment`` and to the vacancies, and makes a vacancy pick the duration row
with the same flag.


Configuration
=============

To mark which job positions are teachers:

1.  Go to menu *School -> Configuration -> Settings* and choose the teacher job
    families (see ``ssi_school``).
2.  Go to menu *Human Resource -> Configuration -> Recruitment -> Recruitment
    Durations* and create the duration rows. Check **Teacher** on the rows used by
    teacher vacancies.

Usage
=====

* A vacancy is a teacher vacancy when the job family of its job position is one of the
  teacher job families of the **company of the vacancy**. The read-only **Teacher**
  field on the vacancy shows the result.
* A teacher vacancy uses only a duration row with **Teacher** checked. A non teacher
  vacancy uses only a row with **Teacher** unchecked. There is no fallback between the
  two: without a matching row the duration is 0 and the expected join date is left
  unchanged.
* A duration row is identified by its reason category, job grade and **Teacher** flag.


Work Instruction
=================

Recruitment Duration
--------------------

* `Create Recruitment Duration <docs/recruitment_reason_duration/01-create.html>`_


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
