# Import des modules
from app.database import SessionLocal, Base, engine
from app.models import Error

# Créer la table si elle n'existe pas (utile si Alembic n'a pas encore créé)
Base.metadata.create_all(bind=engine)

# Obtenir une session DB
db = SessionLocal()

# Ajouter une erreur test
new_error = Error(text="Test error message")
db.add(new_error)
db.commit()
print("Erreur ajoutée avec succès !")

# Lire toutes les erreurs
errors = db.query(Error).all()
print("Toutes les erreurs dans la table :")
for e in errors:
    print(e.id, e.text, e.created_on)

# Fermer la session
db.close()
