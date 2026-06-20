import base64
import csv
import io
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ItImportCsvWizard(models.TransientModel):
    _name = 'it.import.csv.wizard'
    _description = 'Wizard Import CSV Équipements'

    fichier_csv = fields.Binary(string='Fichier CSV', required=True)
    nom_fichier = fields.Char(string='Nom du fichier')

    # Résultats
    nb_crees = fields.Integer(string='Lignes créées', readonly=True)
    nb_ignores = fields.Integer(string='Lignes ignorées (doublons)', readonly=True)
    nb_erreurs = fields.Integer(string='Lignes en erreur', readonly=True)
    rapport = fields.Text(string='Rapport détaillé', readonly=True)
    import_effectue = fields.Boolean(default=False)

    def action_importer(self):
        self.ensure_one()
        if not self.fichier_csv:
            raise ValidationError("Veuillez sélectionner un fichier CSV.")

        contenu = base64.b64decode(self.fichier_csv).decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(contenu), delimiter=',')

        nb_crees = 0
        nb_ignores = 0
        nb_erreurs = 0
        lignes_rapport = []

        categories_valides = [
            'poste_travail', 'serveur', 'imprimante',
            'reseau', 'telephone', 'autre'
        ]

        for i, row in enumerate(reader, start=2):
            try:
                numero_serie = row.get('numero_serie', '').strip()
                nom = row.get('name', '').strip()
                categorie = row.get('categorie', '').strip()

                if not numero_serie or not nom or not categorie:
                    nb_erreurs += 1
                    lignes_rapport.append(
                        f"Ligne {i} - ERREUR : champs obligatoires manquants (name, numero_serie, categorie)"
                    )
                    continue

                if categorie not in categories_valides:
                    nb_erreurs += 1
                    lignes_rapport.append(
                        f"Ligne {i} - ERREUR : catégorie invalide '{categorie}'"
                    )
                    continue

                # Vérifier doublon
                existant = self.env['it.equipement'].search([
                    ('numero_serie', '=', numero_serie)
                ], limit=1)

                if existant:
                    nb_ignores += 1
                    lignes_rapport.append(
                        f"Ligne {i} - IGNORÉ : numéro de série '{numero_serie}' déjà existant ({existant.name})"
                    )
                    continue

                # Créer l'équipement
                vals = {
                    'name': nom,
                    'numero_serie': numero_serie,
                    'categorie': categorie,
                    'marque': row.get('marque', '').strip() or False,
                    'modele': row.get('modele', '').strip() or False,
                    'valeur_achat': float(row.get('valeur_achat', 0) or 0),
                    'date_achat': row.get('date_achat', '').strip() or False,
                    'date_fin_garantie': row.get('date_fin_garantie', '').strip() or False,
                    'site': row.get('site', '').strip() or False,
                    'localisation': row.get('localisation', '').strip() or False,
                    'notes': row.get('notes', '').strip() or False,
                }
                self.env['it.equipement'].create(vals)
                nb_crees += 1
                lignes_rapport.append(f"Ligne {i} - CRÉÉ : {nom} ({numero_serie})")

            except Exception as e:
                nb_erreurs += 1
                lignes_rapport.append(f"Ligne {i} - ERREUR : {str(e)}")

        rapport = "\n".join(lignes_rapport) or "Aucune ligne traitée."

        self.write({
            'nb_crees': nb_crees,
            'nb_ignores': nb_ignores,
            'nb_erreurs': nb_erreurs,
            'rapport': rapport,
            'import_effectue': True,
        })

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'it.import.csv.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }