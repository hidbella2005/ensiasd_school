from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EnsiasdProgram(models.Model):
    _name = "ensiasd.program"
    _description = "Academic Program"
    _rec_name = "name"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True, index="trigram")
    active = fields.Boolean(default=True)
    module_ids = fields.Many2many(
        "ensiasd.module",
        "ensiasd_program_module_rel",
        "program_id",
        "module_id",
        string="Modules",
    )

    _code_unique = models.Constraint(
        "unique(code)",
        "The program code must be unique.",
    )


class EnsiasdModule(models.Model):
    _name = "ensiasd.module"
    _description = "Academic Module"
    _rec_name = "name"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True, index="trigram")
    credits = fields.Float(digits=(4, 2))
    active = fields.Boolean(default=True)
    program_ids = fields.Many2many(
        "ensiasd.program",
        "ensiasd_program_module_rel",
        "module_id",
        "program_id",
        string="Programs",
    )
    teacher_ids = fields.Many2many(
        "ensiasd.teacher",
        "ensiasd_module_teacher_rel",
        "module_id",
        "teacher_id",
        string="Teachers",
    )

    _code_unique = models.Constraint(
        "unique(code)",
        "The module code must be unique.",
    )


class EnsiasdStudent(models.Model):
    _name = "ensiasd.student"
    _description = "Student"
    _rec_name = "name"
    _order = "registration_number"

    registration_number = fields.Char(required=True, index=True)
    name = fields.Char(required=True, index="trigram")
    email = fields.Char()
    phone = fields.Char()
    program_id = fields.Many2one(
        "ensiasd.program",
        required=True,
        ondelete="restrict",
        index=True,
    )
    enrollment_date = fields.Date()
    active = fields.Boolean(default=True)

    _registration_number_unique = models.Constraint(
        "unique(registration_number)",
        "The student registration number must be unique.",
    )


class EnsiasdTeacher(models.Model):
    _name = "ensiasd.teacher"
    _description = "Teacher"
    _rec_name = "name"
    _order = "staff_number"

    staff_number = fields.Char(required=True, index=True)
    name = fields.Char(required=True, index="trigram")
    email = fields.Char()
    phone = fields.Char()
    active = fields.Boolean(default=True)
    module_ids = fields.Many2many(
        "ensiasd.module",
        "ensiasd_module_teacher_rel",
        "teacher_id",
        "module_id",
        string="Modules Taught",
    )

    _staff_number_unique = models.Constraint(
        "unique(staff_number)",
        "The teacher staff number must be unique.",
    )


class EnsiasdSchedule(models.Model):
    _name = "ensiasd.schedule"
    _description = "Teaching Schedule"
    _rec_name = "code"
    _order = "day_of_week, start_hour"

    code = fields.Char(required=True, index=True)
    day_of_week = fields.Selection(
        [
            ("monday", "Monday"),
            ("tuesday", "Tuesday"),
            ("wednesday", "Wednesday"),
            ("thursday", "Thursday"),
            ("friday", "Friday"),
            ("saturday", "Saturday"),
            ("sunday", "Sunday"),
        ],
        required=True,
    )
    start_hour = fields.Float(required=True, digits=(4, 2))
    end_hour = fields.Float(required=True, digits=(4, 2))
    room = fields.Char()
    teacher_id = fields.Many2one(
        "ensiasd.teacher",
        required=True,
        ondelete="restrict",
        index=True,
    )
    module_id = fields.Many2one(
        "ensiasd.module",
        required=True,
        ondelete="restrict",
        index=True,
    )
    program_id = fields.Many2one(
        "ensiasd.program",
        required=True,
        ondelete="restrict",
        index=True,
    )

    _code_unique = models.Constraint(
        "unique(code)",
        "The schedule code must be unique.",
    )

    @api.constrains("start_hour", "end_hour")
    def _check_time_range(self):
        for schedule in self:
            if not (0 <= schedule.start_hour < schedule.end_hour <= 24):
                raise ValidationError(
                    _("Schedule times must be between 0 and 24, with the end after the start.")
                )

    @api.constrains("module_id", "program_id")
    def _check_module_program(self):
        for schedule in self:
            if schedule.module_id and schedule.program_id not in schedule.module_id.program_ids:
                raise ValidationError(_("The module must belong to the selected program."))


class EnsiasdAssessment(models.Model):
    _name = "ensiasd.assessment"
    _description = "Assessment"
    _rec_name = "name"
    _order = "date, start_hour"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True, index="trigram")
    assessment_type = fields.Selection(
        [("control", "Control"), ("exam", "Exam")],
        required=True,
        index=True,
    )
    date = fields.Date(required=True, index=True)
    start_hour = fields.Float(required=True, digits=(4, 2))
    end_hour = fields.Float(required=True, digits=(4, 2))
    room = fields.Char()
    module_id = fields.Many2one(
        "ensiasd.module",
        required=True,
        ondelete="restrict",
        index=True,
    )
    program_id = fields.Many2one(
        "ensiasd.program",
        required=True,
        ondelete="restrict",
        index=True,
    )
    supervisor_ids = fields.Many2many(
        "ensiasd.teacher",
        "ensiasd_assessment_supervisor_rel",
        "assessment_id",
        "teacher_id",
        string="Supervisors",
    )

    _code_unique = models.Constraint(
        "unique(code)",
        "The assessment code must be unique.",
    )

    @api.constrains("start_hour", "end_hour")
    def _check_time_range(self):
        for assessment in self:
            if not (0 <= assessment.start_hour < assessment.end_hour <= 24):
                raise ValidationError(
                    _("Assessment times must be between 0 and 24, with the end after the start.")
                )

    @api.constrains("module_id", "program_id")
    def _check_module_program(self):
        for assessment in self:
            if assessment.module_id and assessment.program_id not in assessment.module_id.program_ids:
                raise ValidationError(_("The module must belong to the selected program."))


class EnsiasdGrade(models.Model):
    _name = "ensiasd.grade"
    _description = "Assessment Grade"
    _rec_name = "assessment_id"
    _order = "student_id, assessment_id"

    student_id = fields.Many2one(
        "ensiasd.student",
        required=True,
        ondelete="restrict",
        index=True,
    )
    assessment_id = fields.Many2one(
        "ensiasd.assessment",
        required=True,
        ondelete="restrict",
        index=True,
    )
    score = fields.Float(required=True, digits=(4, 2))

    _student_assessment_unique = models.Constraint(
        "unique(student_id, assessment_id)",
        "A student can have only one grade per assessment.",
    )

    @api.constrains("score")
    def _check_score(self):
        for grade in self:
            if not 0 <= grade.score <= 20:
                raise ValidationError(_("A grade must be between 0 and 20."))

    @api.constrains("student_id", "assessment_id")
    def _check_student_program(self):
        for grade in self:
            if (
                grade.student_id
                and grade.assessment_id
                and grade.student_id.program_id != grade.assessment_id.program_id
            ):
                raise ValidationError(
                    _("The student and assessment must belong to the same program.")
                )


class EnsiasdModuleResult(models.Model):
    _name = "ensiasd.module.result"
    _description = "Student Module Result"
    _rec_name = "name"
    _order = "student_id, module_id"

    name = fields.Char(compute="_compute_name", store=True)
    student_id = fields.Many2one(
        "ensiasd.student",
        required=True,
        ondelete="restrict",
        index=True,
    )
    module_id = fields.Many2one(
        "ensiasd.module",
        required=True,
        ondelete="restrict",
        index=True,
    )
    control_average = fields.Float(digits=(4, 2))
    exam_score = fields.Float(digits=(4, 2))
    final_score = fields.Float(required=True, digits=(4, 2))

    _student_module_unique = models.Constraint(
        "unique(student_id, module_id)",
        "A student can have only one final result per module.",
    )

    @api.depends("student_id.name", "module_id.name")
    def _compute_name(self):
        for result in self:
            result.name = "%s - %s" % (
                result.student_id.name or "",
                result.module_id.name or "",
            )

    @api.constrains("control_average", "exam_score", "final_score")
    def _check_scores(self):
        for result in self:
            scores = (result.control_average, result.exam_score, result.final_score)
            if any(not 0 <= score <= 20 for score in scores):
                raise ValidationError(_("All module grades must be between 0 and 20."))

    @api.constrains("student_id", "module_id")
    def _check_student_program(self):
        for result in self:
            if (
                result.student_id
                and result.module_id
                and result.student_id.program_id not in result.module_id.program_ids
            ):
                raise ValidationError(
                    _("The student's program must include the selected module.")
                )
