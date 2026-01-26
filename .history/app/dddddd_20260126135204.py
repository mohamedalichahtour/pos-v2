import pandas as pd
from faker import Faker
import random

# Initialisation de Faker
fake = Faker()

# Nombre d'employés à générer
n = 500  # tu peux mettre 500 pour beaucoup plus

# Valeurs possibles
contract_types = ["full_time", "part_time", "intern"]
roles = ["admin", "user", "manager"]
genders = ["M", "F"]

# Génération des données
data = []
for _ in range(n):
    data.append({
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": fake.unique.email(),
        "number": str(fake.unique.random_int(min=1000, max=9999)),
        "contract_type": random.choice(contract_types),
        "gender": random.choice(genders),
        "employee_roles": random.choice(roles)
    })

# Création du DataFrame
df = pd.DataFrame(data)

# Sauvegarde en Excel
df.to_excel("employees_mock.xlsx", index=False)
print("Fichier Excel généré : employees_mock.xlsx")
