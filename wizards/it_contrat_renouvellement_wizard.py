from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ItContratRenouvellementWizard(models.TransientModel):
    _name = 'it.contrat.renouvellement.wizard'
    _description = 'Wizard de renouvellement de contrat'

    contrat_id = fields.Many2one(
        'it.contrat',
        string='Contrat actuel',
        readonly=True
    )
    fournisseur_id = fields.Many2one(
        'res.partner',
        string='Fournisseur',
        readonly=True
    )
    type_contrat = fields.Selection([
        ('maintenance', 'Maintenance'),
        ('licence', 'Licence'),
        ('support', 'Support'),
    ], string='Type', readonly=True)

    nouvelle_date_debut = fields.Date(
        string='Nouvelle date de début',
        required=True
    )
    nouvelle_date_fin = fields.Date(
        string='Nouvelle date de fin',
        required=True
    )
    nouveau_montant = fields.Float(string='Nouveau montant (FCFA)')
    notes = fields.Text(string='Notes')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        contrat_id = self.env.context.get('active_id')
        if contrat_id:
            contrat = self.env['it.contrat'].browse(contrat_id)
            res.update({
                'contrat_id': contrat.id,
                'fournisseur_id': contrat.fournisseur_id.id,
                'type_contrat': contrat.type_contrat,
                'nouvelle_date_debut': contrat.date_fin,
                'nouveau_montant': contrat.montant,
            })
        return res

    def action_renouveler(self):
        self.ensure_one()
        if self.nouvelle_date_fin <= self.nouvelle_date_debut:
            raise ValidationError("La date de fin doit être postérieure à la date de début.")

        # Passer le contrat actuel en "renouvelé"
        self.contrat_id.write({'state': 'renouvele'})

        # Créer le nouveau contrat
        nouveau_contrat = self.env['it.contrat'].create({
            'name': f"{self.contrat_id.name} (Renouvellement)",
            'fournisseur_id': self.fournisseur_id.id,
            'type_contrat': self.type_contrat,
            'date_debut': self.nouvelle_date_debut,
            'date_fin': self.nouvelle_date_fin,
            'montant': self.nouveau_montant,
            'equipement_ids': [(6, 0, self.contrat_id.equipement_ids.ids)],
            'notes': self.notes,
            'state': 'actif',
        })

        # Log dans le chatter du contrat original
        self.contrat_id.message_post(
            body=f"Contrat renouvelé. Nouveau contrat créé : {nouveau_contrat.name}"
        )

        # Ouvrir le nouveau contrat
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'it.contrat',
            'res_id': nouveau_contrat.id,
            'view_mode': 'form',
            'target': 'current',
        }