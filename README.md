# IT Parc - Module Odoo 18
## Gestion de Parc Informatique - TECHPARK CI

Module Odoo 18 personnalisé pour la gestion du parc informatique interne de TECHPARK CI.

---

## Fonctionnalités

### 1. Gestion des équipements
Enregistrement de chaque équipement avec ses caractéristiques techniques (marque, modèle, numéro de série, valeur d'achat, date de garantie). Workflow à quatre états : **Brouillon → Affecté → En maintenance → Retiré**.

### 2. Affectation aux employés
Liaison de chaque équipement à un employé et un département. Historique complet des affectations successives. Wizard de réaffectation permettant de changer d'employé et de département avec saisie du motif.

### 3. Suivi des interventions
Enregistrement de chaque maintenance corrective ou préventive : technicien, dates de début/fin, durée calculée automatiquement, coût et rapport d'intervention. Vue calendrier des interventions planifiées.

### 4. Gestion des contrats fournisseurs
Suivi des contrats de maintenance et de licence : fournisseur, période de validité, montant, équipements couverts. Calcul automatique des jours restants avant expiration. Wizard de renouvellement de contrat.

### 5. Alertes automatiques
Génération d'alertes pour les garanties et contrats expirants. Wizard de scan manuel et déclenchement automatique quotidien par tâche planifiée (`ir.cron`).

### 6. Import en masse (CSV)
Wizard permettant de charger un fichier CSV d'inventaire, de créer les équipements manquants et de détecter les doublons par numéro de série. Rapport d'import détaillé (lignes créées, ignorées, en erreur).

### 7. Rapports PDF (QWeb)
Trois rapports imprimables : fiche individuelle d'équipement, rapport d'inventaire complet, historique des maintenances par période.

### 8. Exports Excel
Trois fichiers téléchargeables : inventaire complet, synthèse des coûts de maintenance, liste des contrats expirant dans les 60 jours.

### 9. Dashboard OWL
Tableau de bord avec indicateurs clés (KPIs) et graphiques, développé en composant OWL. Données chargées via RPC depuis un modèle Python. Inclut les statistiques des équipements, contrats, alertes et tickets.

### 10. Système de tickets d'intervention
Gestion des demandes d'intervention soumises par les employés. Workflow à quatre états : **Nouveau → En cours → Résolu → Annulé**. Assignation d'un technicien, lien vers l'intervention créée, suivi par priorité (faible, normale, haute, urgente). Indicateurs tickets intégrés au dashboard OWL.

---

## Format du fichier CSV d'import

Le fichier CSV doit utiliser le séparateur `,` et contenir les colonnes suivantes :

| Colonne | Obligatoire | Description |
|---|---|---|
| `name` | ✅ | Nom de l'équipement |
| `numero_serie` | ✅ | Numéro de série (unique) |
| `categorie` | ✅ | `poste_travail`, `serveur`, `imprimante`, `reseau`, `telephone`, `autre` |
| `marque` | ❌ | Marque de l'équipement |
| `modele` | ❌ | Modèle |
| `valeur_achat` | ❌ | Valeur en FCFA |
| `date_achat` | ❌ | Format `YYYY-MM-DD` |
| `date_fin_garantie` | ❌ | Format `YYYY-MM-DD` |
| `site` | ❌ | `abidjan_1`, `abidjan_2`, `bouake` |
| `localisation` | ❌ | Localisation précise |
| `notes` | ❌ | Notes libres |

---

## Installation

### Prérequis
- Odoo 18 Enterprise
- Python 3.11+
- PostgreSQL 16+
- Bibliothèque `xlsxwriter` : `pip install xlsxwriter`

### Étapes

1. Copier le dossier `it_parc` dans le répertoire `addons` d'Odoo.

2. Redémarrer le serveur Odoo et mettre à jour le module :
```bash
python odoo-bin -c odoo.conf -u it_parc -d <nom_base>
```

3. Depuis l'interface Odoo : **Paramètres → Activer le mode développeur → Mettre à jour la liste des applications** puis rechercher et installer **IT Parc**.

---

## Groupes de sécurité

| Groupe | Droits |
|---|---|
| **IT Technicien** | Lecture + création d'interventions |
| **IT Manager** | Accès complet (toutes fonctionnalités) |

---

## Auteur

Développé par **TECHPARK CI** — Projet académique Licence 2 Informatique, juin 2026.