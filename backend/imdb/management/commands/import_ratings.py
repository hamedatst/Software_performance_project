# imdb/management/commands/import_ratings.py

import csv
from django.core.management.base import BaseCommand, CommandError
from imdb.models import Ratings

class Command(BaseCommand):
    help = 'Import a CSV of ratings into the Ratings table'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_path',
            help='Path to the ratings CSV file',
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=1000,
            help='Number of records to bulk-insert per batch',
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
                def parse_float(field):
                    v = row[field]
                    return float(v) if v not in (r'\N', '', 'NULL') else None

                def parse_int(field):
                    v = row[field]
                    return int(v) if v not in (r'\N', '', 'NULL') else None

                rating = Ratings(
                    tconst         = row['tconst'],
                    average_rating = parse_float('averageRating') or 0.0,
                    num_votes      = parse_int('numVotes') or 0,
                )
                to_create.append(rating)
                total += 1

            except Exception as e:
                skipped += 1
                self.stderr.write(f"[Line {reader.line_num}] Skipped row: {e}")
                continue

            if len(to_create) >= batch_size:
                try:
                    Ratings.objects.bulk_create(to_create, ignore_conflicts=True)
                except Exception as e:
                    self.stderr.write(f"Error inserting batch ending at row {total}: {e}")
                to_create = []
                self.stdout.write(f"Imported {total} so far (skipped {skipped})")

        # final flush
        if to_create:
            try:
                Ratings.objects.bulk_create(to_create, ignore_conflicts=True)
            except Exception as e:
                self.stderr.write(f"Error inserting final batch: {e}")

        f.close()
        self.stdout.write(self.style.SUCCESS(
            f"Done. Imported {total} ratings, skipped {skipped} rows."
        ))
