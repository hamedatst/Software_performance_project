# imdb/management/commands/import_principals.py

import csv
import json
from django.core.management.base import BaseCommand, CommandError
from imdb.models import Principal

class Command(BaseCommand):
    help = 'Import a CSV of title_principals into the Principals table'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_path',
            help='Path to the principals CSV file',
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=1000,
            help='Number of records to bulk‐insert per batch',
        )

    def handle(self, *args, **options):
        path = options['csv_path']
        batch_size = options['batch_size']

        try:
            f = open(path, newline='', encoding='utf-8')
        except IOError as e:
            raise CommandError(f"Could not open file: {e}")

        reader = csv.DictReader(f)
        to_create = []
        total = 0
        skipped = 0

        for row in reader:
            try:
                # parse and clean fields
                tconst   = row['tconst']
                ordering = int(row['ordering'])
                nconst   = row['nconst']
                category = row['category']

                job = row.get('job')
                if job in (r'\N', 'NULL', ''):
                    job = None

                chars = row.get('characters')
                if chars in (r'\N', 'NULL', '', None):
                    characters = []
                else:
                    characters = json.loads(chars)

                obj = Principal(
                    tconst     = tconst,
                    ordering   = ordering,
                    nconst     = nconst,
                    category   = category,
                    job        = job,
                    characters = characters,
                )
                to_create.append(obj)
                total += 1

            except Exception as e:
                skipped += 1
                self.stderr.write(f"[Line {reader.line_num}] Skipped row: {e}")
                continue

            # flush batch
            if len(to_create) >= batch_size:
                try:
                    Principal.objects.bulk_create(to_create, ignore_conflicts=True)
                except Exception as e:
                    self.stderr.write(f"Error inserting batch ending at row {total}: {e}")
                to_create = []
                self.stdout.write(f"Imported {total} so far (skipped {skipped}).")

        # final flush
        if to_create:
            try:
                Principal.objects.bulk_create(to_create, ignore_conflicts=True)
            except Exception as e:
                self.stderr.write(f"Error inserting final batch: {e}")

        f.close()
        self.stdout.write(self.style.SUCCESS(
            f"Done. Imported {total} principals, skipped {skipped} rows."
        ))
