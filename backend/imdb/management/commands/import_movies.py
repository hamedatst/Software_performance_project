# imdb/management/commands/import_movies.py

import csv
from django.core.management.base import BaseCommand, CommandError
from imdb.models import Movie

class Command(BaseCommand):
    help = 'Import a CSV of movies into the Movie table'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_path',
            help='Path to the movies CSV file',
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
                def parse_int(field):
                    v = row[field]
                    return int(v) if v not in ('NULL', r'\N', '') else None

                def parse_bool(field):
                    return row[field] == '1'

                def parse_list(field):
                    v = row[field]
                    return v.split(',') if v not in ('NULL', r'\N', '') else []

                movie = Movie(
                    tconst          = row['tconst'],
                    title_type      = row['titleType'],
                    primary_title   = row['primaryTitle'],
                    original_title  = row['originalTitle'],
                    is_adult        = parse_bool('isAdult'),
                    start_year      = parse_int('startYear'),
                    end_year        = parse_int('endYear'),
                    runtime_minutes = parse_int('runtimeMinutes'),
                    genres          = parse_list('genres'),
                )
                to_create.append(movie)
                total += 1

            except Exception as e:
                skipped += 1
                self.stderr.write(f"[Line {reader.line_num}] Skipped row: {e}")
                continue

            if len(to_create) >= batch_size:
                try:
                    Movie.objects.bulk_create(to_create, ignore_conflicts=True)
                except Exception as e:
                    self.stderr.write(f"Error inserting batch ending at row {total}: {e}")
                to_create = []
                self.stdout.write(f"Imported {total} so far (skipped {skipped})")

        # final flush
        if to_create:
            try:
                Movie.objects.bulk_create(to_create, ignore_conflicts=True)
            except Exception as e:
                self.stderr.write(f"Error inserting final batch: {e}")

        f.close()
        self.stdout.write(self.style.SUCCESS(
            f"Done. Imported {total} movies, skipped {skipped} rows."
        ))
