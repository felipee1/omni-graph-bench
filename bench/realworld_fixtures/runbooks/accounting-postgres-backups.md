# Accounting database backups

Owner: data-platform.

The accounting service writes every order it consumes to PostgreSQL. Backups run nightly with `pg_dump`; restores are
tested monthly. Schema changes go through EF Core migrations in the accounting project.
