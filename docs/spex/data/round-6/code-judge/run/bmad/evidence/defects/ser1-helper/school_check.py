from app import rules
from app.forms import Contacts
for a in ["jan..novak@example.com", "jan.@example.com", "jiří@example.com", "jan.novak@example.com"]:
    c = Contacts(parent_name="Jan", email=a, phone="1", language="cs")
    print(f"school: is_email({a!r}) = {rules.is_email(a)}; family form stores {c.email!r}")
