from odoo import api,fields,models,_
from odoo.exceptions import ValidationError
import time
import logging
logger = logging.getLogger(__name__) 

class session(models.Model):
    _name = "academic.session"

    name = fields.Char(string="name", required=True)
    
    course_id = fields.Many2one(comodel_name="academic.course",
                               string="Course", required=True)
    
    instructor_id = fields.Many2one(comodel_name="res.partner",
                                   string="Instructor", required=True)
    
        
    start_date = fields.Date(string="Start Date", default=lambda self: time.strftime("%Y-%m-%d"))
    duration = fields.Integer(string="Duration")
    seats = fields.Integer(string="Seats")
    active = fields.Boolean(string="Active", default=True)

    attendee_ids = fields.One2many(
        comodel_name="academic.attendee",
        inverse_name="session_id",
        string="Nambah Attendees"
    )


    taken_seats = fields.Float(string="Taken Seats",
                               compute="_calc_taken_seats")
    
    image_small = fields.Binary("Image Small")
    image_field = fields.Binary("Image Fields")

    state = fields.Selection(string="State",
                             selection=[('draft','Draft'),('open','Open'),('done','Done')],
                             default='draft',
                             required=True,
                             readonly=True)
    
    def action_open(self):
        self.state = 'open'
    def action_done(self):
        self.state = 'done'
    def action_draft(self):
        self.state = 'draft'

    def _calc_taken_seats(self):
        for rec in self:
            if rec.seats > 0:
                rec.taken_seats = 100.0*len(rec.attendee_ids) / rec.seats
            else:
                rec.taken_seats = 0.0

    @api.onchange('seats','attendees_ids')
    def onchange_seats(self):
        for rec in self:
            if rec.seats > 0:
                rec.taken_seats = 100.0*len(rec.attendee_ids) / rec.seats
            else:
                rec.taken_seats = 0.0
    
    @api.constrains('instructor_id','attendee_ids')
    def _check_instructor(self):
        for session in self:
        #penggunaan looping
        #apakah instructor_id ada di salah satu attendee_ids
            #partner_ids = []
            #for att in session.attendee_ids:
            #    partner_ids.append(att.partner_id.id)

            #list comprehension
            partner_ids = [ att.partner_id.id for att in session.attendee_ids]
            #partner_id = [3,4,5,6,7]
            #jika data tidak valid:
            if session.instructor_id.id in partner_ids:
                raise ValidationError('Instructor tidak boleh jadi peserta')
            


    def copy(self, default=None):
        self.ensure_one()
        d = dict(default or {},
                 name=f"Copy of {self.name} "
                 )
        return super(session, self).copy(default=d)
    
    @api.onchange('partner_id')
    def onchange_partner(self):
        self.name = self.partner_id.id
    
    # odoo 19 menggunakan self.env.context.get('active_ids') sebagai pengganti self.ids
    def open_wizard(self):
        logger.info(self.env.context.get('active_ids'))
        view = self.env.ref('academica.create_attendee_form')
        wizard = self.env['academic.create.attendee.wizard'].create({
            #'session_id' : self.id,
            'session_ids': [(4,id) for id in self.env.context.get('active_ids')] # 1,2,3 => [(4,1),(4,2),(4,3)]
            
            })

   

        return {
            'name': 'Add attendee',
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'academic.create.attendee.wizard',
            'views': [(view.id, 'form')],
            'view_id': view.id,
            'target': 'new',
            'res_id': wizard.id,
            'context': self.env.context,
           
        }

        