from odoo import api, fields, models
import sqlite3

#class CreateAttendeeWizard(models.TransientModel):
#    _name = 'academic.create.attendee.wizard'
    
#    name = fields.Char('Name')
    #session_id = fields.Many2one(comodel_name="academic.session", string="Session")
#    partner_id = fields.Many2one(comodel_name="res.partner", string="Partner")
        
#    session_id = fields.Many2one(
#        comodel_name='academic.session',
#        string="Wizard Session",
#    )

#    session_ids = fields.Many2many(
#        comodel_name='academic.session',
#        string="Wizard Sessions",
        #default=lambda self: self.env.context.get('active_ids', []) #add this line
#    )

#    partner_ids = fields.Many2many(
#        comodel_name='res.partner',
#        string="Add partner to session",
        
#    )

class AcademicCreateAttendeeWizard(models.TransientModel):
    _name = 'academic.create.attendee.wizard'
    _description = 'Wizard untuk membuat attendee'

    name = fields.Char(string='Name', related='partner_id.name', store=True)
    session_id = fields.Many2one('academic.session', string='Session')
    partner_id = fields.Many2one('res.partner', string='Partner')
    
    session_ids = fields.Many2many(
        'academic.session', 
        string='Sessions',
        required=True
    )
    partner_ids = fields.Many2many(
        'res.partner', 
        string='Partner',
        required=True
    )

    attendee_ids = fields.One2many(
        comodel_name="academic.attendee",
        inverse_name="session_id",
        string="Nambah Attendees"
    )

    @api.onchange('partner_id')
    def onchange_partner(self):
        self.name = self.partner_id.id

    

    def action_create_attendees(self):
        """Membuat record attendee untuk setiap session dan setiap partner"""
        Attendee = self.env['academic.create.attendee.wizard']  # ganti dengan model attendee Anda
        for wizard in self:
            sessions = wizard.session_ids
            partners = wizard.partner_ids
            # Buat kombinasi Cartesian: setiap session + setiap partner
            for session in sessions:
                for partner in partners:
                    _check_unique_code = models.Constraint(
                        'UNIQUE(session_id, partner_id)',                         # SQL definition
                        'The code must be unique for each record!'  # Error message
                    )
                    Attendee.create({
                        'session_id': session.id,
                        'partner_id': partner.id,
                        # field lain sesuai kebutuhan    
                    })
                    
    
    def action_add_attendee(self):
        self.ensure_one()
        for ses in self.session_ids:
            #Many2many
            ses.attendee_ids = [(0,0,{
                'partner_id': p.id
            }) for p in self.partner_ids]
            # Tambahkan semua partner dari self ke attendee_ids sesi
            # Perintah (4, id, 0) = tambahkan record dengan id tersebut ke relasi

            self.env.cr.execute("""
                UPDATE academic_attendee
                SET name = partner_id::TEXT
                WHERE name IS NULL OR name = '';
            """)

            #One2many
            #elf.session_id.attendee_ids = [(0,0,{
                #'attendee_ids': p.ids 
            #}) for p in self.attendee_ids]
        
    
        return {'type': 'ir.actions.act_window_close'}

    
        