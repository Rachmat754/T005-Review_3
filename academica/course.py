from odoo.exceptions import ValidationError
from odoo import api, fields, models, _

class Course(models.Model):
    _name = 'academic.course'
    
    name = fields.Char('Name')
    description = fields.Text(string="Description", required=True)
    responsible_id = fields.Many2one(
        comodel_name="res.users",
        string="Responsible",
    )


    session_ids = fields.One2many(
            comodel_name="academic.session",
            inverse_name="course_id",
            string="Sessions",
            ondelete="cascade",
            
    )

    _sql_constraints = [
       
        ('check_name_unique','UNIQUE(name)','Field name harus unik'),
        ('check_name_desc','CHECK(name <> description)','Name and description MUST NOT the same'),
    ]

    @api.constrains('name', 'description')
    def _check_name_description(self):
        for record in self:
            if record.name and record.description and record.name == record.description:
                raise ValidationError(_('Name and description cannot be the same!'))
    
    @api.constrains('name')
    def _check_name_unique(self):
        for record in self:
            if record.name:
                existing = self.search([('name', '=', record.name), ('id', '!=', record.id)])
                if existing:
                    raise ValidationError(_('Name must be unique!'))