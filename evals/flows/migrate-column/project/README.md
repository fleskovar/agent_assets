# Customers

SQLite here, and the same SQL runs in production (3 instances, 4 million customers).

A deployment runs `python migrate.py <database>` one time. Then it replaces the instances one by one.
This takes about 10 minutes, and old and new instances serve users during that time. If something goes
wrong, we deploy the previous code again. The migrations are not undone.

`migrate.py` applies each file in `migrations/` that was not applied, in order of name.
