---
tags: [blog, databases]
created: 2012-09-21T00:00
modified: 2015-02-21T00:00
place: Alchevs'k, Ukraine
---

# PostgreSQL dump

Set up a password according to [http://www.postgresql.org/docs/8.4/static/libpq-pgpass.html](http://www.postgresql.org/docs/8.4/static/libpq-pgpass.html) to disable the password prompt:

create a ```.pgpass``` file in the home directory and add the following line:
```
hostname:port:database:username:password
```

(default port: 5432)

Execute:
```bash
chmod 0600 /home/iam/.pgpass
```

Backup bash script:
```bash
#!/bin/sh

BACKUPS_DIR=/path/to/backups/folder
DB_NAME=my_db_name
DB_USER=my_db_user

filename="$BACKUPS_DIR/$DB_NAME_"`eval date +%Y_%m_%d`".dump.gz"
pg_dump $DB_NAME --username $DB_USER | gzip -c > $filename
```

Add a task to crontab:
```bash
crontab -e
```

Restore data:
```bash
gunzip dump_name.dump.gz
psql -d db_name -f dump_name.dump
```

**UPD 2015-02-21**

Create a binary dump:
```bash
pg_dump -h {hostname} -U {username} -F c -b -v -f {path to destination file} {database name}
```

Restore a binary dump:
```bash
pg_restore -h {hostname} -d {database name} -c -U {username} {path to source file}
```
