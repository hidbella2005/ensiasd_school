ENSIASD School
==============

Ce module fournit les modèles Odoo cibles pour tester l'outil ETL du projet
de migration de l'ENSIASD Taroudant. Il ne lit ni ne transforme les fichiers
XLSX : cette partie est prise en charge par l'outil ETL.

Installation
------------

Ajouter le dossier ``addons`` au chemin des modules Odoo, actualiser la liste
des applications, puis installer ``ENSIASD School``. La dépendance
``base_import`` permet aussi de tester un import manuel depuis les vues liste.
Pour l'ETL, attribuer le groupe ``School Manager`` à son utilisateur de service.

Correspondance entre fichiers et modèles
-----------------------------------------

* Étudiants -> ``ensiasd.student`` : ``registration_number``, ``name``,
  ``email``, ``phone``, ``program_id`` (résolu par le code de
  ``ensiasd.program``), ``enrollment_date``.
* Professeurs -> ``ensiasd.teacher`` : ``staff_number``, ``name``, ``email``,
  ``phone``, ``module_ids`` (résolus par le code de ``ensiasd.module``).
* Filières et modules -> ``ensiasd.program`` et ``ensiasd.module``.
  Relier les filières aux modules via ``module_ids`` / ``program_ids`` et les
  professeurs aux modules via ``teacher_ids`` / ``module_ids``.
* Horaires -> ``ensiasd.schedule`` : ``code``, ``day_of_week``, ``start_hour``,
  ``end_hour``, ``room``, ``teacher_id``, ``module_id``, ``program_id``.
  Les jours attendus sont ``monday`` à ``sunday``. Les heures sont décimales :
  08:30 s'écrit ``8.5``.
* Contrôles et examens -> ``ensiasd.assessment`` : ``code``, ``name``,
  ``assessment_type`` (``control`` ou ``exam``), ``date``, ``start_hour``,
  ``end_hour``, ``room``, ``module_id``, ``program_id``, ``supervisor_ids``.
* Notes par contrôle/examen -> ``ensiasd.grade`` : ``student_id``,
  ``assessment_id``, ``score``.
* Notes finales -> ``ensiasd.module.result`` : ``student_id``, ``module_id``,
  ``control_average``, ``exam_score``, ``final_score``.

Utiliser les codes et numéros comme clés stables pour résoudre les relations.
Si les fichiers sources n'ont pas de code pour un horaire ou une évaluation,
l'ETL doit en générer un de manière déterministe et unique. Les notes sont
validées sur une échelle de 0 à 20. La note finale est enregistrée telle que
fournie : le module ne suppose pas de formule de calcul institutionnelle.
