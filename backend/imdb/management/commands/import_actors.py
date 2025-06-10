# imdb/management/commands/import_actors.py

import csv
from django.core.management.base import BaseCommand, CommandError
from imdb.models import Actors

class Command(BaseCommand):
    help = 'Import a CSV of actors into the Actors table'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_path',
            help='Path to the actors CSV file',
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
                # helpers
                def parse_int(field):
                    v = row[field]
                    return int(v) if v not in (r'\N', '') else None

                def parse_list(field):
                    v = row[field]
                    return v.split(',') if v and v not in (r'\N', '') else []

                actor = Actors(
                    nconst             = row['nconst'],
                    primary_name       = row['primaryName'],
                    birth_year         = parse_int('birthYear'),
                    death_year         = parse_int('deathYear'),
                    primary_profession = parse_list('primaryProfession'),
                )
                to_create.append(actor)
                total += 1

            except Exception as e:
                skipped += 1
                self.stderr.write(f"[Line {reader.line_num}] Skipped row: {e}")
                continue

            if len(to_create) >= batch_size:
                try:
                    Actors.objects.bulk_create(to_create, ignore_conflicts=True)
                except Exception as e:
                    self.stderr.write(f"Error inserting batch ending at row {total}: {e}")
                to_create = []
                self.stdout.write(f"Imported {total} so far (skipped {skipped})")

        # final flush
        if to_create:
            try:
                Actors.objects.bulk_create(to_create, ignore_conflicts=True)
            except Exception as e:
                self.stderr.write(f"Error inserting final batch: {e}")

        f.close()
        self.stdout.write(self.style.SUCCESS(
            f"Done. Imported {total} actors, skipped {skipped} rows."
        ))
